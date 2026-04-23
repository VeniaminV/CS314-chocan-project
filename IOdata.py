from models import Member, Provider, Service
from linked_list import LinkedList


def load_members(filename):
    members = LinkedList()

    with open(filename, "r") as file:
        for line in file:
            line = line.strip()

            if not line:
                continue

            parts = line.split(",")

            if len(parts) != 7:
                continue

            member_id = parts[0].strip()
            name = parts[1].strip()
            street = parts[2].strip()
            city = parts[3].strip()
            state = parts[4].strip()
            zip_code = parts[5].strip()
            status = parts[6].strip()

            member = Member(member_id, name, street, city, state, zip_code, status)
            members.insert_sorted(member)

    return members


def load_providers(filename):
    providers = LinkedList()


    with open(filename, "r") as file:
        for line in file:
            line = line.strip()

            if not line:
                 continue

            parts = line.split(",")

            if len(parts) != 6:
                 continue

            provider_id = parts[0].strip()
            name = parts[1].strip()
            street = parts[2].strip()
            city = parts[3].strip()
            state = parts[4].strip()
            zip_code = parts[5].strip()

            provider = Provider(provider_id, name, street, city, state, zip_code)
            providers.insert_sorted(provider)


    return providers


def load_services(filename):
    services = LinkedList()


    with open(filename, "r") as file:
        for line in file:
            line = line.strip()

            if not line:
                continue

            parts = line.split(",")

            if len(parts) != 3:
                continue

            service_code = parts[0].strip()
            service_name = parts[1].strip()
            fee = float(parts[2].strip())

            service = Service(service_code, service_name, fee)
            services.insert_sorted(service)

    return services

# This function is use to write all the reports to a file
def write_report(reports, filename):
    current = reports.head
    count = 0

    with open(filename, "w") as file:
        while current is not None:
            count += 1
            r = current.data

            file.write(f"----- Report number {count} -----\n")
            file.write(f"Current Date/Time: {r.current_datetime}\n")
            file.write(f"Service Date: {r.service_date}\n")
            file.write(f"Provider ID: {r.provider_id}\n")
            file.write(f"Member ID: {r.member_id}\n")
            file.write(f"Service Code: {r.service_code}\n")
            file.write(f"Comments: {r.comments}\n")
            file.write("\n")

            current = current.next

    print(f"Reports written to {filename}")
