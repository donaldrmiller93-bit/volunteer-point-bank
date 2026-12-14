"""Command Line Interface Rules
No SQL or connect(). That is the core's job
No checking the rules of data. That is also done in the core
Just take input, turn it into the appropriate type, and show the user
messages"""

import core

def main():
    """Presents the user with three options; 
    1) Add volunteer 2) Show volunteer q) Quit"""
    core.init_db()
    while True:
        user_input = input("1) Add Volunteer 2) Show Volunteer Q) Quit: ")
        if user_input.strip().casefold() == "q":
            break

if __name__ == "__main__":
    main()