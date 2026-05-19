from models import Member, Provider, Service, Report
from IOdata import load_members, load_providers, load_services, save_members, save_providers
from datetime import datetime
from list import provider_terminal, manager_terminal, operator_terminal, find_member, find_provider, find_service






# ──────────────────────────────────────────────
#  Main
# ──────────────────────────────────────────────

def main():
    members   = load_members()
    providers = load_providers()
    services  = load_services()
    reports   = []

    while True:
        print("\n==========       CHOCAN MENU         ==========")
        print("1. Provider Terminal")
        print("2. Manager Terminal")
        print("3. Operator Terminal")
        print("4. Exit")
        choice = input("\nEnter choice: ").strip()

        if choice == "1":
            provider_terminal(members, providers, services, reports)

        elif choice == "2":
            manager_terminal(members, providers, services, reports)

        elif choice == "3":
            operator_terminal(members, providers)

        elif choice == "4":
            print("Goodbye!")
            break

        else:
            print("Invalid choice. Please enter 1-4.")


if __name__ == "__main__":
    main()
