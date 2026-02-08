from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, func
from sqlalchemy.orm import declarative_base, sessionmaker, relationship


engine = create_engine("sqlite:///contacts.db", echo=False)
Base = declarative_base()
Session = sessionmaker(bind=engine)
session = Session()

class Contact(Base):
    __tablename__ = "contacts"

    id = Column(Integer, primary_key=True)

    name = Column(String, nullable=False, unique=True)
    email = Column(String)
    address = Column(String)

    phones = relationship("PhoneNumber", back_populates="contact", cascade="all, delete")

class PhoneNumber(Base):
    __tablename__ = "phone_numbers"

    id = Column(Integer, primary_key=True)

    number = Column(String, nullable=False, unique=True)

    contact_id = Column(Integer, ForeignKey("contacts.id"), nullable=False)

    contact = relationship("Contact", back_populates="phones")


Base.metadata.create_all(engine)


def add_contact():
    while True:
        name = input("Enter contact name: ").strip()
        if name:
            break
        print("Name is required. Please enter a valid name.")

    if session.query(Contact).filter_by(name=name).first():
        print("Contact already exists.")
        return

    contact = Contact(name=name)

    while True:
        number = input("Enter phone number (press enter to finish): ").strip()
        if number:
            contact.phones.append(PhoneNumber(number=number))
        else:
            if contact.phones:
                break
            print("At least one phone number is required.")

    email = input("Enter email address: ")
    address = input("Enter address: ")

    contact.email = email
    contact.address = address

    session.add(contact)
    session.commit()
    print("Contact added successfully.")


def view_contact():
    name = input("Enter contact name to view: ").strip()

    contact = session.query(Contact)\
        .filter(func.lower(Contact.name).like(f"%{name.lower()}%"))\
        .first()

    if not contact:
        print("Contact not found.")
        return

    print(f"\nName: {contact.name}")
    print(f"Email: {contact.email}")
    print(f"Address: {contact.address}")
    print("Phone Numbers:")

    for phone in contact.phones:
        print(f" - {phone.number}")


def update_contact():
    name = input("Enter contact name to update: ").strip()
    contact = session.query(Contact).filter_by(name=name).first()

    if not contact:
        print("Contact not found.")
        return

    print("Leave field empty to keep current value.")

    contact.phone = input(f"New phone ({contact.phone}): ") or contact.phone
    contact.email = input(f"New email ({contact.email}): ") or contact.email
    contact.address = input(f"New address ({contact.address}): ") or contact.address

    session.commit()
    print("Contact updated successfully.")


def delete_contact():
    name = input("Enter contact name to delete: ").strip()
    contact = session.query(Contact).filter_by(name=name).first()

    if not contact:
        print("Contact not found.")
        return

    session.delete(contact)
    session.commit()
    print("Contact deleted.")


def search_contacts():
    term = input("Enter name to search: ").lower()

    results = session.query(Contact).all()
    found = False

    for contact in results:
        if term in contact.name.lower():
            print(contact.name)
            found = True

    if not found:
        print("No matching contacts found.")


def view_all_contacts():
    contacts = session.query(Contact).order_by(Contact.name).all()

    if not contacts:
        print("No contacts available.")
        return

    print("\nAll Contacts:")
    for c in contacts:
        print(c.name)



def show_menu():
    print("""
--- Super Contact Book (SQLAlchemy Edition) ---
1. Add a new contact
2. View a contact’s details
3. Update a contact’s details
4. Delete a contact
5. Search contacts by name
6. View all contacts
7. Exit
""")


def main():
    while True:
        show_menu()
        choice = input("Choose an option (1-7): ").strip()

        if choice == "1":
            add_contact()
        elif choice == "2":
            view_contact()
        elif choice == "3":
            update_contact()
        elif choice == "4":
            delete_contact()
        elif choice == "5":
            search_contacts()
        elif choice == "6":
            view_all_contacts()
        elif choice == "7":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Try again.")


main()
