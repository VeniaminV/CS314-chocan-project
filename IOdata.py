# =============================================================================
# IOdata.py
# -----------------------------------------------------------------------------
# Handles all file reading and writing for the ChocAn system.
# On startup, load functions read text files into Python lists.
# After any change, save functions write the updated lists back to files.
#
# Also contains sort key helper functions used to keep lists alphabetical.
# =============================================================================

from models import Member, Provider, Service, Report


# =============================================================================
# SECTION 1: SORT KEY HELPERS
# -----------------------------------------------------------------------------
# These small functions return the value to sort by for each object type.
# They are passed to list.sort(key=...) to keep lists alphabetical.
# Using separate named functions makes the sort logic easy to read and reuse
# across both IOdata.py (loading) and list.py (inserting new records).
# =============================================================================

def member_name_key(m):
    # Returns the member's name in lowercase for case-insensitive alphabetical sort
    return m.name.lower()

def provider_name_key(p):
    # Returns the provider's name in lowercase for case-insensitive alphabetical sort
    return p.name.lower()

def service_name_key(s):
    # Returns the service name in lowercase for case-insensitive alphabetical sort
    return s.service_name.lower()


# =============================================================================
# SECTION 2: LOAD FUNCTIONS
# -----------------------------------------------------------------------------
# Each load function opens a text file, reads it line by line, creates objects,
# appends them to a list, then sorts the list alphabetically before returning.
#
# Default parameter values (filename="members.txt") mean callers can just write
# load_members() without specifying the filename every time.
# =============================================================================

def load_members(filename="members.txt"):
    """
    Read members.txt and return a list of Member objects sorted by name.

    File format (comma-separated, one member per line):
      member_id, name, street, city, state, zip_code, status
    """
    members = []    # start with an empty list

    try:
        with open(filename, "r") as f:
            for line in f:
                line = line.strip()     # remove newline and extra whitespace

                if not line:
                    continue            # skip blank lines

                # Split by comma and strip whitespace from each field
                parts = [p.strip() for p in line.split(",")]

                if len(parts) != 7:
                    continue            # skip lines that don't have exactly 7 fields

                # Member(*parts) unpacks the list as individual constructor arguments:
                # same as Member(parts[0], parts[1], parts[2], ..., parts[6])
                members.append(Member(*parts))

    except FileNotFoundError:
        print(f"Error: could not find {filename}")

    # Sort the full list alphabetically by name before returning
    members.sort(key=member_name_key)
    return members


def load_providers(filename="providers.txt"):
    """
    Read providers.txt and return a list of Provider objects sorted by name.

    File format (comma-separated, one provider per line):
      provider_id, name, street, city, state, zip_code
    """
    providers = []

    try:
        with open(filename, "r") as f:
            for line in f:
                line = line.strip()

                if not line:
                    continue

                parts = [p.strip() for p in line.split(",")]

                if len(parts) != 6:
                    continue            # providers have 6 fields (no status field)

                providers.append(Provider(*parts))

    except FileNotFoundError:
        print(f"Error: could not find {filename}")

    # Sort alphabetically by name
    providers.sort(key=provider_name_key)
    return providers


def load_services(filename="services.txt"):
    """
    Read services.txt and return a list of Service objects sorted by service name.

    File format (comma-separated, one service per line):
      service_code, service_name, fee
    """
    services = []

    try:
        with open(filename, "r") as f:
            for line in f:
                line = line.strip()

                if not line:
                    continue

                parts = [p.strip() for p in line.split(",")]

                if len(parts) != 3:
                    continue            # services have exactly 3 fields

                # float(parts[2]) converts the fee string to a decimal number
                services.append(Service(parts[0], parts[1], float(parts[2])))

    except FileNotFoundError:
        print(f"Error: could not find {filename}")

    # Sort alphabetically by service name
    services.sort(key=service_name_key)
    return services


def load_reports(filename="reports.txt"):
    """
    Read reports.txt and return a list of Report objects in the order stored.
    Reports are stored in labeled blocks (one block per report).
    Records are kept in the order received — no sorting.

    File format (one block per report):
      ----- Report number N -----
      Current Date/Time: MM-DD-YYYY HH:MM:SS
      Service Date: MM-DD-YYYY
      Provider ID: XXXXXXXXX
      Member ID: XXXXXXXXX
      Service Code: XXXXXX
      Comments: ...
      (blank line)
    """
    reports = []

    # Temporary variables to hold one block's fields while we parse it
    current_datetime = None
    service_date     = None
    provider_id      = None
    member_id        = None
    service_code     = None
    comments         = ""

    try:
        with open(filename, "r") as f:
            for line in f:
                line = line.strip()

                # Skip the "---- Report number N ----" separator lines
                if line.startswith("-----"):
                    continue

                # Parse each labeled field by splitting on ": " once
                # split(": ", 1) means split at the first ": " only,
                # so comments containing ": " don't get cut wrong
                if line.startswith("Current Date/Time:"):
                    current_datetime = line.split(": ", 1)[1]

                elif line.startswith("Service Date:"):
                    service_date = line.split(": ", 1)[1]

                elif line.startswith("Provider ID:"):
                    provider_id = line.split(": ", 1)[1]

                elif line.startswith("Member ID:"):
                    member_id = line.split(": ", 1)[1]

                elif line.startswith("Service Code:"):
                    service_code = line.split(": ", 1)[1]

                elif line.startswith("Comments:"):
                    # Comments field may be empty, so check before splitting
                    comments = line.split(": ", 1)[1] if ": " in line else ""

                elif line == "":
                    # A blank line signals the end of one report block
                    # If we have all required fields, build and store the Report
                    if all([current_datetime, service_date,
                            provider_id, member_id, service_code]):
                        reports.append(Report(
                            current_datetime, service_date,
                            provider_id, member_id, service_code, comments
                        ))
                    # Reset temporary variables for the next block
                    current_datetime = None
                    service_date     = None
                    provider_id      = None
                    member_id        = None
                    service_code     = None
                    comments         = ""

    except FileNotFoundError:
        pass    # No reports file yet — fine on first run, start with empty list

    return reports


# =============================================================================
# SECTION 3: SAVE FUNCTIONS
# -----------------------------------------------------------------------------
# Write the current in-memory list back to the text file.
# Called after any add, update, or delete operation so changes are not lost.
# Opening in "w" mode overwrites the entire file with the current list.
# =============================================================================

def save_members(members, filename="members.txt"):
    """Write the full members list back to members.txt."""
    with open(filename, "w") as f:
        for m in members:
            # Write each member as a single comma-separated line
            f.write(f"{m.person_id},{m.name},{m.street},{m.city},"
                    f"{m.state},{m.zip_code},{m.status}\n")


def save_providers(providers, filename="providers.txt"):
    """Write the full providers list back to providers.txt."""
    with open(filename, "w") as f:
        for p in providers:
            f.write(f"{p.person_id},{p.name},{p.street},{p.city},"
                    f"{p.state},{p.zip_code}\n")


def save_reports(reports, filename="reports.txt"):
    """
    Write all report records to reports.txt in labeled block format.
    Called after a new service is billed so the record survives a restart.
    Uses "w" mode so the file is always a clean complete copy of the current list.
    """
    with open(filename, "w") as f:
        for i, r in enumerate(reports, start=1):
            # Write one labeled block per report — same format as the original file
            f.write(f"----- Report number {i} -----\n")
            f.write(f"Current Date/Time: {r.current_datetime}\n")
            f.write(f"Service Date: {r.service_date}\n")
            f.write(f"Provider ID: {r.provider_id}\n")
            f.write(f"Member ID: {r.member_id}\n")
            f.write(f"Service Code: {r.service_code}\n")
            f.write(f"Comments: {r.comments}\n")
            f.write("\n")   # blank line separates blocks


def clear_reports(filename="reports.txt"):
    """
    Erase all records from reports.txt after the weekly accounting run.
    Opening a file in "w" mode with nothing written truncates it to empty.
    This resets the system for the next weekly reporting cycle.
    """
    with open(filename, "w") as f:
        pass    # opening in "w" and writing nothing clears the file