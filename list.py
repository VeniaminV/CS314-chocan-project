# =============================================================================
# list.py
# -----------------------------------------------------------------------------
# Contains all terminal logic and helper functions for the ChocAn system.
#
# Three terminals:
#   provider_terminal  — validate members, bill services, get directory
#   manager_terminal   — run weekly reports
#   operator_terminal  — add / remove / update members and providers
#
# find_member, find_provider, find_service are also exported so main.py
# can import them directly.
# =============================================================================

from models import Member, Provider, Report
from IOdata import (
    save_members,
    save_providers,
    save_reports,
    clear_reports,
    member_name_key,
    provider_name_key,
)
from reports import (
    generate_all_member_reports,
    generate_all_provider_reports,
    generate_summary_report,
    generate_eft_report,
    generate_provider_directory,
    run_weekly_accounting,
)
from datetime import datetime
import bisect


# =============================================================================
# SECTION 1: SEARCH HELPERS
# -----------------------------------------------------------------------------
# Loop through a list and return the matching object, or None if not found.
# Same functions from your original list.py skeleton.
# =============================================================================

def find_member(members, member_id):
    # Loop through members and return the one whose person_id matches
    for m in members:
        if m.person_id == str(member_id):
            return m
    return None

def find_provider(providers, provider_id):
    # Loop through providers and return the one whose person_id matches
    for p in providers:
        if p.person_id == str(provider_id):
            return p
    return None

def find_service(services, service_code):
    # Loop through services and return the one whose service_code matches
    for s in services:
        if s.service_code == str(service_code):
            return s
    return None


# =============================================================================
# SECTION 2: ALPHABETICAL INSERT HELPER
# -----------------------------------------------------------------------------
# Inserts a new item into the list at the correct alphabetical position
# so the list stays sorted without re-sorting the whole thing every time.
# bisect.bisect_left finds the right index efficiently.
# =============================================================================

def insert_alphabetical(lst, item, key_func):
    """
    Insert item into lst in alphabetical order by key_func.
    Example: insert_alphabetical(members, new_member, member_name_key)
    """
    keys  = [key_func(x) for x in lst]
    index = bisect.bisect_left(keys, key_func(item))
    lst.insert(index, item)


# =============================================================================
# SECTION 3: PROVIDER TERMINAL
# -----------------------------------------------------------------------------
# Provider logs in with their ID, then can validate members,
# bill services, or view the provider directory.
# =============================================================================

def provider_terminal(members, providers, services, reports):
    """Main loop for the Provider Terminal."""

    print("---------------------------------------------------")

    # Provider logs in with their 9-digit ID
    provider_id = input("\nEnter Provider ID: ").strip()
    provider    = find_provider(providers, provider_id)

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
            validate_member(members)

        elif choice == "2":
            record_service(members, services, reports, provider)

        elif choice == "3":
            generate_provider_directory(services)

        elif choice == "4":
            break

        else:
            print("Invalid choice. Please enter 1-4.")


def validate_member(members):
    """
    Ask for a member ID and show Validated / Member Suspended / Invalid Number.
    Returns the Member object in case the caller needs it.
    """
    member_id = input("Enter Member ID: ").strip()
    member    = find_member(members, member_id)

    if not member:
        print("Invalid Number")
    elif member.is_suspended():
        print("Member Suspended")
    else:
        print("Validated")

    return member


def record_service(members, services, reports, provider):
    """
    Full billing flow:
      1. Validate member
      2. Enter date of service
      3. Enter service code -> system shows name
      4. Provider confirms
      5. Optional comments
      6. Record saved to disk
      7. Fee displayed
    """

    # Step 1: validate member
    member_id = input("Enter Member ID: ").strip()
    member    = find_member(members, member_id)

    if not member:
        print("Invalid Number")
        return

    if member.is_suspended():
        print("Member Suspended")
        return

    print("Validated")

    # Step 2: date of service (may differ from today if billing was delayed)
    service_date = input("Enter date of service (MM-DD-YYYY): ").strip()

    # Step 3: service code lookup
    service_code = input("Enter Service Code (6 digits): ").strip()
    service      = find_service(services, service_code)

    if not service:
        print("Error: Service code not found.")
        return

    # Step 4: provider confirms the service name is correct
    print(f"Service: {service.service_name}")
    confirm = input("Is this correct? (yes/no): ").strip().lower()

    if confirm != "yes":
        print("Billing cancelled.")
        return

    # Step 5: optional comments
    comments = input("Enter comments (optional, max 100 chars): ").strip()[:100]

    # Step 6: build the record and save it
    current_datetime = datetime.now().strftime("%m-%d-%Y %H:%M:%S")

    report = Report(
        current_datetime,
        service_date,
        provider.person_id,
        member_id,
        service_code,
        comments
    )

    reports.append(report)
    save_reports(reports)  # write full list to disk immediately

    # Step 7: show fee to provider
    print(f"\nService recorded successfully.")
    print(f"Fee to be paid: ${service.fee:.2f}")


# =============================================================================
# SECTION 4: MANAGER TERMINAL
# -----------------------------------------------------------------------------
# Manager can run any individual report or all reports at once.
# Matches your original manager_terminal skeleton exactly.
# =============================================================================

def manager_terminal(members, providers, services, reports):
    """Main loop for the Manager Terminal."""

    print("---------------------------------------------------")
    while True:
        print("\n--- Manager Terminal ---")
        print("1. Do Member Reports")
        print("2. Do Provider Reports")
        print("3. Do Summary Report")
        print("4. Do EFT Report")
        print("5. Run All Weekly Reports")
        print("6. Back")
        choice = input("\nEnter choice: ").strip()

        if choice == "1":
            generate_all_member_reports(reports, members, providers, services)

        elif choice == "2":
            generate_all_provider_reports(reports, members, providers, services)

        elif choice == "3":
            generate_summary_report(reports, providers, services)

        elif choice == "4":
            generate_eft_report(reports, providers, services)

        elif choice == "5":
            # Run all four reports then clear records for next week
            run_weekly_accounting(reports, members, providers, services)
            clear_reports()
            reports.clear()
            print("Weekly records cleared for next cycle.")

        elif choice == "6":
            break

        else:
            print("Invalid choice. Please enter 1-6.")


# =============================================================================
# SECTION 5: OPERATOR TERMINAL
# -----------------------------------------------------------------------------
# Operator can add, remove, or update members and providers.
# Matches your original operator_terminal skeleton exactly.
# =============================================================================

def operator_terminal(members, providers):
    """Main loop for the Operator Terminal."""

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
            add_member(members)

        elif choice == "2":
            remove_member(members)

        elif choice == "3":
            update_member(members)

        elif choice == "4":
            add_provider(providers)

        elif choice == "5":
            remove_provider(providers)

        elif choice == "6":
            update_provider(providers)

        elif choice == "7":
            break

        else:
            print("Invalid choice. Please enter 1-7.")


# =============================================================================
# SECTION 6: OPERATOR HELPER FUNCTIONS
# =============================================================================

def add_member(members):
    """Prompt for new member details, insert alphabetically, save to file."""
    print("\n-- Add Member --")
    member_id = input("  Member ID (9 digits): ").strip()

    if find_member(members, member_id):
        print("Error: A member with that ID already exists.")
        return

    name     = input("  Name: ").strip()
    street   = input("  Street: ").strip()
    city     = input("  City: ").strip()
    state    = input("  State (2 letters): ").strip()
    zip_code = input("  Zip Code (5 digits): ").strip()
    status   = input("  Status (active/suspended) [active]: ").strip() or "active"

    new_member = Member(member_id, name, street, city, state, zip_code, status)
    insert_alphabetical(members, new_member, member_name_key)
    save_members(members)
    print(f"Member '{name}' added successfully.")


def remove_member(members):
    """Find member by ID, remove from list, save to file."""
    print("\n-- Remove Member --")
    member_id = input("  Enter Member ID to remove: ").strip()
    member    = find_member(members, member_id)

    if not member:
        print("Member not found.")
        return

    members.remove(member)
    save_members(members)
    print(f"Member '{member.name}' removed successfully.")


def update_member(members):
    """Find member by ID, prompt for new values, re-insert alphabetically, save."""
    print("\n-- Update Member --")
    member_id = input("  Enter Member ID to update: ").strip()
    member    = find_member(members, member_id)

    if not member:
        print("Member not found.")
        return

    print("Press Enter to keep the current value.")

    # Show current value in brackets — pressing Enter keeps it unchanged
    name     = input(f"  Name [{member.name}]: ").strip()     or member.name
    street   = input(f"  Street [{member.street}]: ").strip() or member.street
    city     = input(f"  City [{member.city}]: ").strip()     or member.city
    state    = input(f"  State [{member.state}]: ").strip()   or member.state
    zip_code = input(f"  Zip [{member.zip_code}]: ").strip()  or member.zip_code
    status   = input(f"  Status [{member.status}]: ").strip() or member.status

    # Remove old, re-insert updated (name may have changed so position could shift)
    members.remove(member)
    updated = Member(member_id, name, street, city, state, zip_code, status)
    insert_alphabetical(members, updated, member_name_key)
    save_members(members)
    print(f"Member '{name}' updated successfully.")


def add_provider(providers):
    """Prompt for new provider details, insert alphabetically, save to file."""
    print("\n-- Add Provider --")
    provider_id = input("  Provider ID (9 digits): ").strip()

    if find_provider(providers, provider_id):
        print("Error: A provider with that ID already exists.")
        return

    name     = input("  Name: ").strip()
    street   = input("  Street: ").strip()
    city     = input("  City: ").strip()
    state    = input("  State (2 letters): ").strip()
    zip_code = input("  Zip Code (5 digits): ").strip()

    new_provider = Provider(provider_id, name, street, city, state, zip_code)
    insert_alphabetical(providers, new_provider, provider_name_key)
    save_providers(providers)
    print(f"Provider '{name}' added successfully.")


def remove_provider(providers):
    """Find provider by ID, remove from list, save to file."""
    print("\n-- Remove Provider --")
    provider_id = input("  Enter Provider ID to remove: ").strip()
    provider    = find_provider(providers, provider_id)

    if not provider:
        print("Provider not found.")
        return

    providers.remove(provider)
    save_providers(providers)
    print(f"Provider '{provider.name}' removed successfully.")


def update_provider(providers):
    """Find provider by ID, prompt for new values, re-insert alphabetically, save."""
    print("\n-- Update Provider --")
    provider_id = input("  Enter Provider ID to update: ").strip()
    provider    = find_provider(providers, provider_id)

    if not provider:
        print("Provider not found.")
        return

    print("Press Enter to keep the current value.")

    name     = input(f"  Name [{provider.name}]: ").strip()     or provider.name
    street   = input(f"  Street [{provider.street}]: ").strip() or provider.street
    city     = input(f"  City [{provider.city}]: ").strip()     or provider.city
    state    = input(f"  State [{provider.state}]: ").strip()   or provider.state
    zip_code = input(f"  Zip [{provider.zip_code}]: ").strip()  or provider.zip_code

    providers.remove(provider)
    updated = Provider(provider_id, name, street, city, state, zip_code)
    insert_alphabetical(providers, updated, provider_name_key)
    save_providers(providers)
    print(f"Provider '{name}' updated successfully.")