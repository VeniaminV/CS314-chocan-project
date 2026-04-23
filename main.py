from models import Member, Provider, Service, Report
from linked_list import LinkedList
from IOdata import load_members, load_providers, load_services, write_report


def main():
    members_list = load_members("members.txt")
    providers_list = load_providers("providers.txt")
    services_list = load_services("services.txt")

    
    print("-----------------------------------------------------------------------------------------------------------")
    print("\n\n\n\n\t\t\t\t MEMBERS testing HERE ----- MEMBERS testing HERE ----- MEMBERS testing HERE")
    members_list.display_all()

    
    print("-----------------------------------------------------------------------------------------------------------")
    print("\n\n\n\n\t\t\t\t PROVIDERS testing HERE ----- PROVIDERS testing HERE ----- PROVIDERS testing HERE ")
    providers_list.display_all()

    
    print("-----------------------------------------------------------------------------------------------------------")
    print("\n\n\n\n\t\t\t\t SERVICES testing HERE ----- SERVICES testing HERE ----- SERVICES testing HERE")
    services_list.display_all()


    reports = LinkedList()

    # Assuming records are created 
    r1 = Report("04-22-2026 10:00:00", "04-22-2026",
                "444444444", "111111111", "598470", "do something 1")

    r2 = Report("04-22-2026 11:00:00", "04-22-2026",
                "555555555", "222222222", "883948", "do something 2")

    r3 = Report("04-22-2026 12:00:00", "04-22-2026",
                "444444444", "111111111", "123456", "do something 3")

    reports.insert_sorted(r1)
    reports.insert_sorted(r2)
    reports.insert_sorted(r3)

                        
    print("-----------------------------------------------------------------------------------------------------------")
    print("\n\t\tALL REPORTS tesing HERE ------------ ALL REPORTS testing HERE ----------ALL REPORTS testing HERE:")
    reports.display_all()

    write_report(reports, "reports.txt")




if __name__ == "__main__":
    main()