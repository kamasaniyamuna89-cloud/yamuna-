# solar_system.py - Solar Power Home Energy Monitoring System

import numpy as np
import matplotlib.pyplot as plt
from dataclasses import dataclass
from datetime import datetime

# -------------------- Configuration Parameters --------------------
@dataclass
class SystemConfig:
    # Solar panel system
    panel_capacity_kw: float = 5.0          # Total DC power of panels (kWp)
    panel_efficiency: float = 0.85          # Derating factor (inverter, losses, etc.)

    # Battery storage
    battery_capacity_kwh: float = 10.0      # Usable capacity (kWh)
    battery_charge_efficiency: float = 0.92 # Round-trip efficiency
    battery_min_soc: float = 0.10           # Minimum state of charge (10%)

    # Grid & pricing (example values in USD)
    import_price_per_kwh: float = 0.25      # Cost to buy from grid ($/kWh)
    export_price_per_kwh: float = 0.10      # Selling price to grid ($/kWh)

    # Carbon offset factor (local grid average)
    co2_per_kwh_kg: float = 0.45            # kg CO₂ per kWh from grid


class SolarPanel:
    """Simulates solar panel generation based on sunlight intensity."""
    def __init__(self, capacity_kw, efficiency):
        self.capacity_kw = capacity_kw
        self.efficiency = efficiency

    def generate(self, hour):
        """
        Returns the energy generated in kWh for a given hour (0-23).
        Uses a sine-like curve: peak at solar noon (hour 12).
        """
        # Sunlight factor: 0 at midnight, peaks at noon, 0 again at midnight
        sunlight_factor = max(0, np.sin((hour - 6) * np.pi / 12))  # Max at 12, zero before 6 and after 18
        # Generate energy (kWh) for this hour
        energy_kwh = self.capacity_kw * self.efficiency * sunlight_factor
        return energy_kwh


class Battery:
    """Energy storage system with charge/discharge limits."""
    def __init__(self, capacity_kwh, charge_efficiency, min_soc):
        self.capacity_kwh = capacity_kwh
        self.charge_efficiency = charge_efficiency
        self.min_soc = min_soc
        self.current_charge_kwh = capacity_kwh * 0.50  # Start at 50%

    def charge(self, energy_kwh):
        """Add energy to battery, respecting capacity."""
        energy_net = energy_kwh * self.charge_efficiency
        space_available = self.capacity_kwh - self.current_charge_kwh
        if energy_net > space_available:
            energy_net = space_available
        self.current_charge_kwh += energy_net
        return energy_net  # Return the actual energy stored

    def discharge(self, energy_kwh):
        """Take energy from battery, respecting min SOC."""
        energy_net = energy_kwh / self.charge_efficiency  # Loss when discharging
        energy_available = self.current_charge_kwh - (self.capacity_kwh * self.min_soc)
        if energy_net > energy_available:
            energy_net = energy_available
        self.current_charge_kwh -= energy_net
        return energy_net  # Return the actual energy supplied

    def get_soc(self):
        """State of charge as percentage."""
        return (self.current_charge_kwh / self.capacity_kwh) * 100

    def reset(self):
        """Reset to initial state (for multiple simulations)."""
        self.current_charge_kwh = self.capacity_kwh * 0.50


class Home:
    """Simulates household electricity consumption."""
    def __init__(self, base_load_kw=0.4, peak_multiplier=2.5):
        self.base_load_kw = base_load_kw
        self.peak_multiplier = peak_multiplier

    def get_consumption(self, hour):
        """
        Returns the energy consumed (kWh) in a given hour (0-23).
        Higher in morning (7-9) and evening (18-21).
        """
        # Build a realistic daily profile
        if 6 <= hour < 9:      # Morning peak
            factor = 2.0
        elif 18 <= hour < 22:  # Evening peak
            factor = 2.5
        elif 22 <= hour < 6:   # Night (low usage)
            factor = 0.5
        else:                  # Daytime (moderate)
            factor = 1.2

        # Add some randomness for realism
        noise = np.random.uniform(0.9, 1.1)
        load_kw = self.base_load_kw * factor * noise
        return load_kw  # kWh for this hour


class Grid:
    """Represents the utility grid (import/export tracking)."""
    def __init__(self, import_price, export_price):
        self.import_price = import_price
        self.export_price = export_price
        self.energy_imported_kwh = 0.0
        self.energy_exported_kwh = 0.0
        self.cost_import = 0.0
        self.revenue_export = 0.0

    def import_energy(self, energy_kwh):
        self.energy_imported_kwh += energy_kwh
        self.cost_import += energy_kwh * self.import_price

    def export_energy(self, energy_kwh):
        self.energy_exported_kwh += energy_kwh
        self.revenue_export += energy_kwh * self.export_price

    def get_net_cost(self):
        return self.cost_import - self.revenue_export


class Simulation:
    """Runs the 24‑hour simulation."""
    def __init__(self, config=SystemConfig()):
        self.config = config
        self.panel = SolarPanel(config.panel_capacity_kw, config.panel_efficiency)
        self.battery = Battery(config.battery_capacity_kwh,
                               config.battery_charge_efficiency,
                               config.battery_min_soc)
        self.home = Home()
        self.grid = Grid(config.import_price_per_kwh, config.export_price_per_kwh)

        # Storage for hourly results
        self.hourly_generation = []
        self.hourly_consumption = []
        self.hourly_grid_import = []
        self.hourly_grid_export = []
        self.hourly_battery_charge = []
        self.hourly_battery_discharge = []
        self.hourly_soc = []

    def run_hour(self, hour):
        """Simulate a single hour (0-23)."""
        # Step 1: Generate solar power
        gen_kwh = self.panel.generate(hour)
        self.hourly_generation.append(gen_kwh)

        # Step 2: Get household consumption
        cons_kwh = self.home.get_consumption(hour)
        self.hourly_consumption.append(cons_kwh)

        # Step 3: Energy balance
        net_kwh = gen_kwh - cons_kwh

        # Default values
        battery_charged = 0.0
        battery_discharged = 0.0
        grid_import = 0.0
        grid_export = 0.0

        if net_kwh > 0:
            # Surplus: charge battery first, then export to grid
            battery_charged = self.battery.charge(net_kwh)
            remaining_surplus = net_kwh - battery_charged
            if remaining_surplus > 0.001:
                grid_export = remaining_surplus
                self.grid.export_energy(grid_export)
        else:
            # Deficit: discharge battery first, then import from grid
            energy_needed = abs(net_kwh)
            battery_discharged = self.battery.discharge(energy_needed)
            remaining_deficit = energy_needed - battery_discharged
            if remaining_deficit > 0.001:
                grid_import = remaining_deficit
                self.grid.import_energy(grid_import)

        # Store results for this hour
        self.hourly_grid_import.append(grid_import)
        self.hourly_grid_export.append(grid_export)
        self.hourly_battery_charge.append(battery_charged)
        self.hourly_battery_discharge.append(battery_discharged)
        self.hourly_soc.append(self.battery.get_soc())

    def run(self):
        """Run simulation for 24 hours."""
        self.battery.reset()  # Start fresh
        # Clear previous runs
        self.hourly_generation = []
        self.hourly_consumption = []
        self.hourly_grid_import = []
        self.hourly_grid_export = []
        self.hourly_battery_charge = []
        self.hourly_battery_discharge = []
        self.hourly_soc = []

        for hour in range(24):
            self.run_hour(hour)

    def get_summary(self):
        """Return a dictionary with daily totals and financials."""
        total_gen = sum(self.hourly_generation)
        total_cons = sum(self.hourly_consumption)
        total_import = sum(self.hourly_grid_import)
        total_export = sum(self.hourly_grid_export)
        battery_net = sum(self.hourly_battery_charge) - sum(self.hourly_battery_discharge)

        net_cost = self.grid.get_net_cost()
        # What it would have cost without solar (all consumption from grid)
        cost_without_solar = total_cons * self.config.import_price_per_kwh
        savings = cost_without_solar - net_cost

        # CO2 offset
        co2_avoided = total_gen * self.config.co2_per_kwh_kg

        return {
            "total_generation_kwh": total_gen,
            "total_consumption_kwh": total_cons,
            "total_grid_import_kwh": total_import,
            "total_grid_export_kwh": total_export,
            "battery_net_charge_kwh": battery_net,
            "final_battery_soc_pct": self.battery.get_soc(),
            "grid_net_cost_usd": net_cost,
            "cost_without_solar_usd": cost_without_solar,
            "savings_usd": savings,
            "co2_avoided_kg": co2_avoided
        }

    def plot_results(self):
        """Plot a bar chart of energy flows over 24 hours."""
        hours = np.arange(24)
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10))

        # Top: Generation vs Consumption
        ax1.bar(hours - 0.2, self.hourly_generation, width=0.4, label='Solar Generation', color='gold')
        ax1.bar(hours + 0.2, self.hourly_consumption, width=0.4, label='Home Consumption', color='skyblue')
        ax1.set_xlabel('Hour of Day')
        ax1.set_ylabel('Energy (kWh)')
        ax1.set_title('Daily Solar Generation vs Home Consumption')
        ax1.legend()
        ax1.grid(True, alpha=0.3)

        # Bottom: Battery SOC and Grid interaction
        ax2.plot(hours, self.hourly_soc, marker='o', linestyle='-', color='green', label='Battery SOC (%)')
        ax2.set_xlabel('Hour of Day')
        ax2.set_ylabel('Battery State of Charge (%)')
        ax2.set_title('Battery Status Throughout the Day')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        ax2.set_ylim(0, 110)

        plt.tight_layout()
        plt.show()


# -------------------- Main Execution --------------------
def main():
    print("=" * 60)
    print("  ☀️ SOLAR POWER HOME ENERGY MONITORING SYSTEM")
    print("=" * 60)

    # Use default configuration, but allow some customisation
    config = SystemConfig()

    print("\n⚙️  System Configuration:")
    print(f"   Panel Capacity: {config.panel_capacity_kw} kWp")
    print(f"   Battery Capacity: {config.battery_capacity_kwh} kWh")
    print(f"   Electricity Price: ${config.import_price_per_kwh}/kWh")
    print(f"   Feed-in Tariff: ${config.export_price_per_kwh}/kWh")

    # Run simulation
    sim = Simulation(config)
    sim.run()

    # Display results
    summary = sim.get_summary()

    print("\n📊 DAILY ENERGY SUMMARY")
    print("-" * 40)
    print(f"☀️  Total Solar Generated:       {summary['total_generation_kwh']:.2f} kWh")
    print(f"🏠 Total Home Consumption:       {summary['total_consumption_kwh']:.2f} kWh")
    print(f"🔋 Battery Net Charge:            {summary['battery_net_charge_kwh']:.2f} kWh")
    print(f"⚡ Grid Imported:                 {summary['total_grid_import_kwh']:.2f} kWh")
    print(f"⚡ Grid Exported:                 {summary['total_grid_export_kwh']:.2f} kWh")
    print(f"🔋 Final Battery SOC:             {summary['final_battery_soc_pct']:.1f} %")

    print("\n💰 FINANCIAL SUMMARY")
    print("-" * 40)
    print(f"💵 Grid Cost (net):              ${summary['grid_net_cost_usd']:.2f}")
    print(f"💵 Cost without solar:           ${summary['cost_without_solar_usd']:.2f}")
    print(f"✅ Savings today:                ${summary['savings_usd']:.2f}")

    print("\n🌱 ENVIRONMENTAL IMPACT")
    print("-" * 40)
    print(f"🌍 CO₂ Emissions Avoided:        {summary['co2_avoided_kg']:.2f} kg")
    print("   (Equivalent to saving approx. "
          f"{summary['co2_avoided_kg']/0.45:.1f} kWh of grid electricity)")

    # Ask to plot
    plot_choice = input("\n📈 Show energy flow chart? (y/n): ").strip().lower()
    if plot_choice == 'y':
        sim.plot_results()

    print("\n✅ Simulation complete. Goodbye!")


if __name__ == "__main__":
    main()