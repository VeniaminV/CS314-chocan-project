from models import Member, Provider, Service, Report
from IOdata import load_members, load_providers, load_services, save_members, save_providers, member_name_key, provider_name_key
from datetime import datetime

# ─────────────────────────────
#  Helpers

def find_member(members, member_id):
    for m in members:
        if m.person_id == str(member_id):
            return m
    return None
def find_provider(providers, provider_id):
    for p in providers:
        if p.person_id == str(provider_id):
            return p
    return None
def find_service(services, service_code):
    for s in services:
        if s.service_code == str(service_code):
            return s
    return None


# ───────────────────────────
#  Provider Section (for the menu choice, I did not complete the functions so I commented them out and give them a pass)
def provider_terminal(members, providers, services, reports):
    print("---------------------------------------------------")
    provider_id = input("\nEnter Provider ID: ").strip()
    provider = find_provider(providers, provider_id)

    if not provider:
        print("Invalid Provider ID.")
        return

    print(f"\nWelcome, {provider.name}!")
    print("---------------------------------------------------")

    while True:
        print("\n--- Provider Terminal ---")
        print("1. Validate Member")
        print("2. Record Service")
        print("3. View Provider Directory")
        print("4. Back")
        choice = input("\nEnter choice: ").strip()

        if choice == "1":
            pass
            #validate_member(members)

        elif choice == "2":
            pass
            #record_service(members, services, reports, provider_id)

        elif choice == "3":
            pass
            #view_provider_directory(providers)

        elif choice == "4":
            break

        else:
            print("Invalid choice. Please enter 1-4.")


# ──────────────────────────────────────────────
#  Manager Section (for the menu choice, I did not complete the functions so I commented them out and give them a pass)


def manager_terminal(members, providers, services, reports):
    print("---------------------------------------------------")
    while True:
        print("\n--- Manager Terminal ---")
        print("1. Do Member Reports")
        print("2. Do Provider Reports")
        print("3. Do Summary Report")
        print("4. Do EFT Report")
        print("5. Back")
        choice = input("\nEnter choice: ").strip()

        if choice == "1":
            pass

        elif choice == "2":
            pass
            #generate_provider_reports(providers, members, reports, services)

        elif choice == "3":
            pass
            #generate_summary_report(providers, members, reports, services)

        elif choice == "4":
            pass
            #generate_eft_report(providers, reports, services)

        elif choice == "5":
            break

        else:
            print("Invalid choice. Please enter 1-5.")



# ──────────────────────────────────────────────
#  Operator Section (for the menu choice, I did not complete the functions so I commented them out and give them a pass)


def operator_terminal(members, providers):
    print("---------------------------------------------------")
    while True:
        print("\n--- Operator Terminal ---")
        print("1. Add Member")
        print("2. Remove Member")
        print("3. Update Member")
        print("4. Add Provider")
        print("5. Remove Provider")
        print("6. Update Provider")
        print("7. Back")
        choice = input("\nEnter choice: ").strip()

        if choice == "1":
            pass
            #add_member(members)

        elif choice == "2":
            pass
            #remove_member(members)

        elif choice == "3":
            pass
            #update_member(members)

        elif choice == "4":
            pass
            #add_provider(providers)

        elif choice == "5":
            pass
            #remove_provider(providers)

        elif choice == "6":
            pass
            #update_provider(providers)

        elif choice == "7":
            break

        else:
            print("Invalid choice. Please enter 1-7.")
