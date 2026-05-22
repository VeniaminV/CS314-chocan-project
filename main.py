# =============================================================================
# main.py
# -----------------------------------------------------------------------------
# Entry point for the ChocAn Data Processing System.
# Loads all data from files, then runs the main menu loop.
#
# File structure:
#   main.py               — entry point, main menu
#   list.py               — imports and re-exports from terminal modules
#   provider_terminal.py  — Provider Terminal logic
#   manager_terminal.py   — Manager Terminal logic
#   operator_terminal.py  — Operator Terminal logic
#   helpers.py            — shared search and insert helpers
#   reports.py            — all report generation
#   IOdata.py             — all file reading and writing
#   models.py             — all data classes
# =============================================================================

from models import Member, Provider, Service, Report
from IOdata import load_members, load_providers, load_services, load_reports, save_members, save_providers
from datetime import datetime
from list import provider_terminal, manager_terminal, operator_terminal, find_member, find_provider, find_service


# =============================================================================
# MAIN FUNCTION
# =============================================================================

def main():
    #Load all data from files into memory ──────────────────────────────────
    # Each load function reads a text file and returns a sorted Python list.
    # If a file doesn't exist yet, the load function returns an empty list.
    members   = load_members()      # from members.txt,  sorted alphabetically by name
    providers = load_providers()    # from providers.txt, sorted alphabetically by name
    services  = load_services()     # from services.txt,  sorted alphabetically by name
    reports   = load_reports()      # from reports.txt,   in the order they were received

    # Main menu loop ─────────────────────────────────────────────────────
    # Keeps running until the user selects Exit (option 4).
    # Each terminal has its own inner loop and returns here when done.
    while True:
        print("\n==========       CHOCAN MENU         ==========")
        print("1. Provider Terminal")
        print("2. Manager Terminal")
        print("3. Operator Terminal")
        print("4. Exit")
        choice = input("\nEnter choice: ").strip()

        if choice == "1":
            # Enter the provider terminal
            provider_terminal(members, providers, services, reports)

        elif choice == "2":
            # Enter the manager terminal
            manager_terminal(members, providers, services, reports)

        elif choice == "3":
            # Enter the operator terminal
            # Only needs members and providers — operators don't touch services or reports
            operator_terminal(members, providers)

        elif choice == "4":
            print("Goodbye!")
            break

        else:
            print("Invalid choice. Please enter 1-4.")



if __name__ == "__main__":
    main()