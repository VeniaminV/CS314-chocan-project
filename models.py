# =============================================================================
# models.py
# -----------------------------------------------------------------------------
# Defines all data classes used throughout the ChocAn system.
# These are plain Python classes — no file I/O or business logic here,
# just data storage and display.
#
# Class hierarchy:
#   Person          <- base class (shared fields for Member and Provider)
#   ├── Member      <- a ChocAn customer who receives services
#   └── Provider    <- a health care professional who bills services
#   Service         <- one entry in the Provider Directory
#   Report          <- one completed service transaction record
# =============================================================================


# -----------------------------------------------------------------------------
# CLASS: Person  (Base Class)
# -----------------------------------------------------------------------------
# Stores the contact/identification fields shared by both Member and Provider.
# We use a base class so we don't repeat these fields in both child classes.
# -----------------------------------------------------------------------------
class Person:
    def __init__(self, person_id, name, street, city, state, zip_code):
        # str() ensures IDs are always stored as strings, not integers
        self.person_id = str(person_id)
        self.name      = name
        self.street    = street
        self.city      = city
        self.state     = state
        self.zip_code  = str(zip_code)

    def display(self):
        # Prints all shared contact info to the terminal
        print(f"ID: {self.person_id}")
        print(f"Name: {self.name}")
        print(f"Address: {self.street}, {self.city}, {self.state} {self.zip_code}")

    def get_name(self):
        # Returns the name — used by sort key functions in IOdata.py
        return self.name


# -----------------------------------------------------------------------------
# CLASS: Member  (inherits from Person)
# -----------------------------------------------------------------------------
# A Member is a ChocAn customer who pays monthly fees to receive services.
# The only extra field compared to Person is: status ("active" or "suspended")
# Suspended members have unpaid fees and cannot receive services.
# -----------------------------------------------------------------------------
class Member(Person):
    def __init__(self, member_id, name, street, city, state, zip_code, status="active"):
        # Call Person's __init__ to set all the shared fields
        super().__init__(member_id, name, street, city, state, zip_code)
        # .lower() normalizes capitalization so "Active" and "active" both work
        self.status = status.lower()

    def is_suspended(self):
        # Returns True if the member's fees are overdue — used during validation
        return self.status == "suspended"

    def display(self):
        # Print the Member header, then call parent display() for shared fields,
        # then print the extra status field
        print("\t####### Member #######")
        super().display()
        print(f"Status: {self.status}")


# -----------------------------------------------------------------------------
# CLASS: Provider  (inherits from Person)
# -----------------------------------------------------------------------------
# A Provider is a health care professional (dietitian, internist, etc.)
# who gives services to ChocAn members and bills ChocAn for payment.
# No extra fields beyond what Person already stores.
# -----------------------------------------------------------------------------
class Provider(Person):
    def __init__(self, provider_id, name, street, city, state, zip_code):
        # Just pass everything up to Person — no extra fields needed
        super().__init__(provider_id, name, street, city, state, zip_code)

    def display(self):
        # Print the Provider header, then call parent display() for shared fields
        print("\t##### Provider ##### ")
        super().display()


# -----------------------------------------------------------------------------
# CLASS: Service
# -----------------------------------------------------------------------------
# Represents one entry in the Provider Directory.
# Each service has a unique 6-digit code, a name, and a fee.
# The services list is loaded from services.txt at startup.
# -----------------------------------------------------------------------------
class Service:
    def __init__(self, service_code, service_name, fee):
        self.service_code = str(service_code)   # 6-digit code
        self.service_name = service_name         # up to 20 characters
        self.fee          = float(fee)           # up to $999.99

    def display(self):
        # Prints service details to the terminal
        print("\t##### Service #####")
        print(f"Code: {self.service_code}")
        print(f"Name: {self.service_name}")
        print(f"Fee: ${self.fee:.2f}")   # :.2f formats to exactly 2 decimal places

    def get_name(self):
        # Returns service name — used by sort key function in IOdata.py
        return self.service_name


# -----------------------------------------------------------------------------
# CLASS: Report
# -----------------------------------------------------------------------------
# Represents one completed service transaction — created every time a provider
# bills a service. This is the core transaction record of the whole system.
#
# Required fields per project spec:
#   - current_datetime : when the record was received (MM-DD-YYYY HH:MM:SS)
#   - service_date     : when the service was actually provided (MM-DD-YYYY)
#   - provider_id      : 9-digit provider number
#   - member_id        : 9-digit member number
#   - service_code     : 6-digit service code
#   - comments         : optional notes from the provider (up to 100 characters)
# -----------------------------------------------------------------------------
class Report:
    def __init__(self, current_datetime, service_date,
                 provider_id, member_id, service_code, comments=""):
        self.current_datetime = current_datetime
        self.service_date     = service_date
        self.provider_id      = str(provider_id)
        self.member_id        = str(member_id)
        self.service_code     = str(service_code)
        self.comments         = comments

    def display(self):
        # Prints all record fields to the terminal
        print("######## Report Record #########")
        print(f"Current Date/Time: {self.current_datetime}")
        print(f"Service Date: {self.service_date}")
        print(f"Provider ID: {self.provider_id}")
        print(f"Member ID: {self.member_id}")
        print(f"Service Code: {self.service_code}")
        print(f"Comments: {self.comments}")

    def get_name(self):
        # Returns the timestamp — used if reports ever need to be sorted
        return self.current_datetime