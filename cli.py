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
        elif user_input.strip() == "2":
            show_volunteer()
        elif user_input.strip() == "1":
            add_volunteer_menu()
        

def show_volunteer():
    """Shows the volunteer requested based on volunteer id number"""
    try:
        volunteer_id = int(input("Please Enter Volunteer ID: "))
    except ValueError:
        print("Volunteer ID must be a number")
        return
    else:
        v = core.get_volunteer(volunteer_id)
        if v is None:
            print("No Volunteer with that ID")
            return
        
        print(f"""
        Volunteer ID: {v.volunteer_id}
        First Name: {v.first_name}
        Last Name: {v.last_name}
        Phone: {v.phone or "-"}
        Email: {v.email or "-"}
        Joined on: {v.join_date}
        Invited on: {v.invited_date or "-"}
        Status: {v.status}
        """)
        
def add_volunteer_menu():
    """Takes the users input and tries to added it as a volunteer in the database"""
    first_name = input("First Name: ")
    last_name = input("Last Name: ")
    phone = input("Phone: ").strip()
    email = input("Email: ").strip()
    if phone == "":
        phone = None
    if email == "":
        email = None
    try:
        volunteer_id = core.add_volunteer(first_name, last_name, phone=phone, email=email) 
    except ValueError as e:
        print(f"ValueError {e}")
        return
    else:
        print(f"Added Volunteer #{volunteer_id}")

        
if __name__ == "__main__":
    main()