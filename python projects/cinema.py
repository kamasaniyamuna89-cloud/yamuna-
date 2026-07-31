# cinema.py - Cinema Hall Row Sitting Arrangement System

class Seat:
    """Represents a single seat in the cinema hall."""
    def __init__(self, row, col):
        self.row = row
        self.col = col
        self.is_booked = False

    def book(self):
        """Book this seat if available."""
        if self.is_booked:
            return False
        self.is_booked = True
        return True

    def cancel(self):
        """Cancel booking for this seat."""
        if not self.is_booked:
            return False
        self.is_booked = False
        return True

    def __str__(self):
        return "B" if self.is_booked else "A"


class CinemaHall:
    """Manages the entire seating arrangement of the cinema hall."""
    def __init__(self, rows, cols):
        self.rows = rows
        self.cols = cols
        # Create a 2D grid of Seat objects
        self.seats = [[Seat(r, c) for c in range(cols)] for r in range(rows)]

    def display_layout(self):
        """Print a visual representation of the seating."""
        # Header with column numbers
        print("\n" + " " * 4, end="")
        for c in range(self.cols):
            print(f"{c+1:3}", end="")
        print("\n" + "   " + "-" * (self.cols * 3))

        for r in range(self.rows):
            print(f"{r+1:2} |", end="")
            for c in range(self.cols):
                seat = self.seats[r][c]
                print(f" {seat} ", end="")
            print("|")

        print("   " + "-" * (self.cols * 3))
        print("Legend: A = Available, B = Booked\n")

    def book_seats(self, row, col_start, col_end=None):
        """
        Book a single seat (col_end=None) or a range of seats in the same row.
        Returns (success, message, list_of_booked_seat_positions).
        """
        if row < 0 or row >= self.rows:
            return False, f"Row {row+1} is out of range (1-{self.rows}).", []

        if col_end is None:
            col_end = col_start

        if col_start < 0 or col_end >= self.cols or col_start > col_end:
            return False, f"Invalid column range (1-{self.cols}).", []

        booked_positions = []
        for c in range(col_start, col_end + 1):
            seat = self.seats[row][c]
            if seat.is_booked:
                return False, f"Seat ({row+1}, {c+1}) is already booked.", []
            booked_positions.append((row+1, c+1))

        # All seats are available – book them
        for c in range(col_start, col_end + 1):
            self.seats[row][c].book()

        return True, f"Successfully booked {len(booked_positions)} seat(s).", booked_positions

    def cancel_seats(self, row, col_start, col_end=None):
        """Cancel booking for a single seat or a range."""
        if row < 0 or row >= self.rows:
            return False, f"Row {row+1} is out of range."

        if col_end is None:
            col_end = col_start

        if col_start < 0 or col_end >= self.cols or col_start > col_end:
            return False, f"Invalid column range."

        cancelled_positions = []
        for c in range(col_start, col_end + 1):
            seat = self.seats[row][c]
            if not seat.is_booked:
                return False, f"Seat ({row+1}, {c+1}) is not booked.", []
            cancelled_positions.append((row+1, c+1))

        for c in range(col_start, col_end + 1):
            self.seats[row][c].cancel()

        return True, f"Successfully cancelled {len(cancelled_positions)} seat(s).", cancelled_positions

    def get_statistics(self):
        """Return total, available, booked, and occupancy percentage."""
        total = self.rows * self.cols
        booked = sum(1 for row in self.seats for seat in row if seat.is_booked)
        available = total - booked
        occupancy = (booked / total) * 100 if total > 0 else 0
        return {
            "total": total,
            "available": available,
            "booked": booked,
            "occupancy": f"{occupancy:.1f}%"
        }

    def display_statistics(self):
        stats = self.get_statistics()
        print("\n--- Hall Statistics ---")
        print(f"Total seats: {stats['total']}")
        print(f"Available:   {stats['available']}")
        print(f"Booked:      {stats['booked']}")
        print(f"Occupancy:   {stats['occupancy']}")
        print("------------------------\n")


def get_int_input(prompt, min_val=1, max_val=None):
    """Repeatedly ask for an integer within a range."""
    while True:
        try:
            value = int(input(prompt))
            if min_val is not None and value < min_val:
                print(f"Value must be at least {min_val}.")
                continue
            if max_val is not None and value > max_val:
                print(f"Value must be at most {max_val}.")
                continue
            return value
        except ValueError:
            print("Please enter a valid integer.")


def main():
    print("=" * 50)
    print("   🎬 CINEMA HALL SEATING SYSTEM")
    print("=" * 50)

    # Initialise hall with default dimensions (can be customised)
    rows = 8
    cols = 10
    hall = CinemaHall(rows, cols)

    while True:
        print("\nMAIN MENU")
        print("1. Display seating layout")
        print("2. Book seats")
        print("3. Cancel booking")
        print("4. Show statistics")
        print("5. Exit")
        choice = get_int_input("Enter your choice (1-5): ", 1, 5)

        if choice == 1:
            hall.display_layout()

        elif choice == 2:
            # Book seats
            hall.display_layout()
            row = get_int_input(f"Enter row number (1-{rows}): ", 1, rows) - 1
            col_start = get_int_input(f"Enter starting column (1-{cols}): ", 1, cols) - 1
            single = input("Book a single seat? (y/n): ").strip().lower()
            if single == 'y':
                col_end = col_start
            else:
                col_end = get_int_input(f"Enter ending column (1-{cols}): ", col_start+1, cols) - 1

            success, msg, positions = hall.book_seats(row, col_start, col_end)
            print(msg)
            if success and positions:
                print(f"Booked: {positions}")
                hall.display_layout()

        elif choice == 3:
            # Cancel booking
            hall.display_layout()
            row = get_int_input(f"Enter row number (1-{rows}): ", 1, rows) - 1
            col_start = get_int_input(f"Enter starting column (1-{cols}): ", 1, cols) - 1
            single = input("Cancel a single seat? (y/n): ").strip().lower()
            if single == 'y':
                col_end = col_start
            else:
                col_end = get_int_input(f"Enter ending column (1-{cols}): ", col_start+1, cols) - 1

            success, msg, positions = hall.cancel_seats(row, col_start, col_end)
            print(msg)
            if success and positions:
                print(f"Cancelled: {positions}")
                hall.display_layout()

        elif choice == 4:
            hall.display_statistics()

        elif choice == 5:
            print("Thank you for using the Cinema Seating System. Goodbye!")
            break


if __name__ == "__main__":
    main()