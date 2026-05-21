class Person:
  def __init__(self, person_id, name, street, city, state, zip_code):
      self.person_id = str(person_id)
      self.name = name
      self.street = street
      self.city = city
      self.state = state
      self.zip_code = str(zip_code)

  def display(self):
      print(f"ID: {self.person_id}")
      print(f"Name: {self.name}")
      print(f"Address: {self.street}, {self.city}, {self.state} {self.zip_code}")

  def get_name(self):
      return self.name


class Member(Person):
  def __init__(self, member_id, name, street, city, state, zip_code, status="active"):
      super().__init__(member_id, name, street, city, state, zip_code)
      self.status = status.lower()

  def is_suspended(self):
      return self.status == "suspended"

  def display(self):
      print("\t####### Member #######")
      super().display()
      print(f"Status: {self.status}")


class Provider(Person):
  def __init__(self, provider_id, name, street, city, state, zip_code):
      super().__init__(provider_id, name, street, city, state, zip_code)

  def display(self):
      print("\t##### Provider ##### ")
      super().display()

class Service:
    def __init__(self, service_code, service_name, fee):
        self.service_code = str(service_code)
        self.service_name = service_name
        self.fee = float(fee)

    def display(self):
        print("\t##### Service #####")
        print(f"Code: {self.service_code}")
        print(f"Name: {self.service_name}")
        print(f"Fee: ${self.fee:.2f}")


    def get_name(self):
        return self.service_name

class Report:
    def __init__(self, current_datetime, service_date,
                 provider_id, member_id, service_code, comments=""):

        self.current_datetime = current_datetime
        self.service_date = service_date
        self.provider_id = str(provider_id)
        self.member_id = str(member_id)
        self.service_code = str(service_code)
        self.comments = comments

    def display(self):
        print("######## Report Record #########")
        print(f"Current Date/Time: {self.current_datetime}")
        print(f"Service Date: {self.service_date}")
        print(f"Provider ID: {self.provider_id}")
        print(f"Member ID: {self.member_id}")
        print(f"Service Code: {self.service_code}")
        print(f"Comments: {self.comments}")

    def get_name(self):
         return self.current_datetime
    