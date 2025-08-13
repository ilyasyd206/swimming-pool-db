import sqlite3
import os


class SwimmingPoolDatabase:
    def __init__(self, db_name='swimming_pool.db'):
        self.db_name = db_name
        self.connection = None
        self.cursor = None
        self.connect()

    def connect(self):
        self.connection = sqlite3.connect(self.db_name)
        self.cursor = self.connection.cursor()

    def close(self):
        if self.connection:
            self.connection.close()

    def initialize_db(self):
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS Customers (
            CustomerID INTEGER PRIMARY KEY AUTOINCREMENT,
            Name TEXT NOT NULL,
            Email TEXT NOT NULL,
            Age INTEGER NOT NULL,
            MembershipID INTEGER,
            FOREIGN KEY (MembershipID) REFERENCES Memberships(MembershipID)
        )
        ''')
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS Memberships (
            MembershipID INTEGER PRIMARY KEY AUTOINCREMENT,
            MembershipType TEXT NOT NULL,
            Price REAL NOT NULL,
            DurationMonths INTEGER NOT NULL,
            Benefits TEXT
        )
        ''')
        self.connection.commit()

    def load_data(self):
        if os.path.exists('customers.csv') and os.path.exists('memberships.csv'):
            self.cursor.execute('DELETE FROM Customers')
            self.cursor.execute('DELETE FROM Memberships')
            self.cursor.execute('DELETE FROM sqlite_sequence WHERE name="Customers"')
            self.cursor.execute('DELETE FROM sqlite_sequence WHERE name="Memberships"')
            self.connection.commit()

            with open('memberships.csv', 'r') as file:
                memberships = file.readlines()[1:]
                for line in memberships:
                    data = line.strip().split(',')
                    if len(data) == 4:
                        self.cursor.execute('''
                        INSERT INTO Memberships (MembershipType, Price, DurationMonths, Benefits)
                        VALUES (?, ?, ?, ?)
                        ''', data)
                    else:
                        pass

            with open('customers.csv', 'r') as file:
                customers = file.readlines()[1:]
                for line in customers:
                    data = line.strip().split(',')
                    if len(data) == 4:
                        self.cursor.execute('''
                        INSERT INTO Customers (Name, Email, Age, MembershipID)
                        VALUES (?, ?, ?, ?)
                        ''', data)
                    else:
                        pass
            self.connection.commit()

    def save_data(self):
        self.cursor.execute('SELECT * FROM Customers')
        customers = self.cursor.fetchall()
        with open('customers.csv', 'w') as file:
            file.write('CustomerID,Name,Email,Age,MembershipID\n')
            for customer in customers:
                file.write(','.join(map(str, customer)) + '\n')

        self.cursor.execute('SELECT * FROM Memberships')
        memberships = self.cursor.fetchall()
        with open('memberships.csv', 'w') as file:
            file.write('MembershipID,MembershipType,Price,DurationMonths,Benefits\n')
            for membership in memberships:
                file.write(','.join(map(str, membership)) + '\n')

    def insert_customer(self, name, email, age, membership_id):
        self.cursor.execute('''
        INSERT INTO Customers (Name, Email, Age, MembershipID)
        VALUES (?, ?, ?, ?)
        ''', (name, email, age, membership_id))
        self.connection.commit()

    def insert_membership(self, membership_type, price, duration_months, benefits):
        self.cursor.execute('''
        INSERT INTO Memberships (MembershipType, Price, DurationMonths, Benefits)
        VALUES (?, ?, ?, ?)
        ''', (membership_type, price, duration_months, benefits))
        self.connection.commit()

    def update_customer(self, customer_id, name=None, email=None, age=None, membership_id=None):
        updates = []
        parameters = []
        if name:
            updates.append('Name = ?')
            parameters.append(name)
        if email:
            updates.append('Email = ?')
            parameters.append(email)
        if age:
            updates.append('Age = ?')
            parameters.append(age)
        if membership_id:
            updates.append('MembershipID = ?')
            parameters.append(membership_id)
        parameters.append(customer_id)
        query = 'UPDATE Customers SET ' + ', '.join(updates) + ' WHERE CustomerID = ?'
        self.cursor.execute(query, parameters)
        self.connection.commit()

    def update_membership(self, membership_id, membership_type=None, price=None, duration_months=None, benefits=None):
        updates = []
        parameters = []
        if membership_type:
            updates.append('MembershipType = ?')
            parameters.append(membership_type)
        if price:
            updates.append('Price = ?')
            parameters.append(price)
        if duration_months:
            updates.append('DurationMonths = ?')
            parameters.append(duration_months)
        if benefits:
            updates.append('Benefits = ?')
            parameters.append(benefits)
        parameters.append(membership_id)
        query = 'UPDATE Memberships SET ' + ', '.join(updates) + ' WHERE MembershipID = ?'
        self.cursor.execute(query, parameters)
        self.connection.commit()

    def display_customers(self):
        self.cursor.execute('SELECT * FROM Customers')
        return self.cursor.fetchall()

    def display_memberships(self):
        self.cursor.execute('SELECT * FROM Memberships')
        return self.cursor.fetchall()

    def sort_customers(self, by):
        self.cursor.execute(f'SELECT * FROM Customers ORDER BY {by}')
        return self.cursor.fetchall()

    def sort_memberships(self, by):
        self.cursor.execute(f'SELECT * FROM Memberships ORDER BY {by}')
        return self.cursor.fetchall()


def main():
    db = SwimmingPoolDatabase()
    db.initialize_db()

    # Load initial data
    db.load_data()

    # Display data
    print("Customers:")
    for customer in db.display_customers():
        print(customer)

    print("\nMemberships:")
    for membership in db.display_memberships():
        print(membership)

    # Insert new data
    db.insert_customer("Illia Sydorchuk", "Illia@example.com", 18, 2)
    db.insert_membership("Premium", 49.99, 6, "Access to all pools, Free towels")

    print("\nCustomers:")
    for customer in db.display_customers():
        print(customer)

    print("\nMemberships:")
    for membership in db.display_memberships():
        print(membership)

    # Update data
    db.update_customer(1, email="newemail@example.com")
    db.update_membership(1, price=39.99)

    print("\nCustomers:")
    for customer in db.display_customers():
        print(customer)

    print("\nMemberships:")
    for membership in db.display_memberships():
        print(membership)

    db.update_customer(1, age=19)
    db.update_membership(1, duration_months=3)

    print("\nUpdated Customers:")
    for customer in db.display_customers():
        print(customer)

    print("\nUpdated Memberships:")
    for membership in db.display_memberships():
        print(membership)

    db.insert_customer("Peter Parker", "parker@example.com", 30, 2)
    db.insert_membership("Standart", 9.99, 3, "Access to common pools")

    db.insert_customer("Geralt from Rivia", "witcher@example.com", 60, 1)
    db.insert_membership("Standart+", 17.99, 6, "Access to common pools,Free towels")

    print("\nUpdated Customers:")
    for customer in db.display_customers():
        print(customer)

    print("\nUpdated Memberships:")
    for membership in db.display_memberships():
        print(membership)

    print("\nSorted Customers by Name:")
    for customer in db.sort_customers("Name"):
        print(customer)

    print("\nSorted Memberships by Price:")
    for membership in db.sort_memberships("Price"):
        print(membership)

    db.save_data()

    db.close()


if __name__ == "__main__":
    main()
