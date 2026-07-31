import random
import sys

def get_integer_input(prompt):
    """Repeatedly ask the user for a valid integer."""
    while True:
        try:
            value = int(input(prompt))
            return value
        except ValueError:
            print("❌ Please enter a valid integer.")

def play_game(lower=1, upper=100):
    """
    Main game loop.
    Parameters:
        lower (int): minimum possible number (inclusive)
        upper (int): maximum possible number (inclusive)
    """
    # Generate the secret number
    secret = random.randint(lower, upper)
    attempts = 0

    print(f"\n🎯 I'm thinking of a number between {lower} and {upper}.")
    print("Can you guess it?\n")

    while True:
        guess = get_integer_input("👉 Your guess: ")
        attempts += 1

        if guess < lower or guess > upper:
            print(f"⚠️  Please guess within the range {lower}–{upper}.")
            continue

        if guess < secret:
            print("📈 Too low! Try again.")
        elif guess > secret:
            print("📉 Too high! Try again.")
        else:
            print(f"\n🎉 Congratulations! You guessed it in {attempts} attempts.")
            break

def main():
    """Main program flow with replay option."""
    print("=" * 50)
    print("         🔢 NUMBER GUESSING GAME")
    print("=" * 50)

    while True:
        # Ask for custom range or use default
        custom = input("\nDo you want to set a custom range? (y/n): ").strip().lower()
        if custom == 'y':
            lower = get_integer_input("Enter lower bound: ")
            upper = get_integer_input("Enter upper bound: ")
            if lower >= upper:
                print("❌ Lower bound must be less than upper bound. Using default 1–100.")
                lower, upper = 1, 100
        else:
            lower, upper = 1, 100

        play_game(lower, upper)

        # Ask to play again
        again = input("\nPlay again? (y/n): ").strip().lower()
        if again != 'y':
            print("\n👋 Thanks for playing! Goodbye.")
            sys.exit(0)

if __name__ == "__main__":
    main()