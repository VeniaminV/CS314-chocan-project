# =============================================================================
# reports.py
# -----------------------------------------------------------------------------
# Generates all required ChocAn output files.
# Called by manager_terminal.py.
#
# Output files produced:
#   MemberName_MM-DD-YYYY.txt      - one per member who got services this week
#   ProviderName_MM-DD-YYYY.txt    - one per provider who billed this week
#   SummaryReport_MM-DD-YYYY.txt   - manager summary of all providers
#   EFT_MM-DD-YYYY.txt             - payment file for banking
#   ProviderDirectory.txt          - alphabetical list of all services
#
# All files are written locally — nothing is actually emailed (per spec).
# =============================================================================

from datetime import datetime


# =============================================================================
# HELPER: today_str()
# Returns today's date as MM-DD-YYYY string for use in filenames.
# =============================================================================

def today_str():
    return datetime.now().strftime("%m-%d-%Y")


# =============================================================================
# INTERNAL HELPER: find_in_list()
# -----------------------------------------------------------------------------
# Generic search used only inside reports.py.
# Searches a list for an object where obj.attribute == value.
# Returns the object if found, or None if not found.
# =============================================================================

def find_in_list(lst, attribute, value):
    for item in lst:
        if getattr(item, attribute) == str(value):
            return item
    return None


# =============================================================================
# INTERNAL HELPER: _build_summary_data()
# -----------------------------------------------------------------------------
# Calculates total consultations and fee per provider from the reports list.
# Used by both generate_summary_report() and generate_eft_report() so we
# don't repeat the same calculation in two places.
# =============================================================================

def _build_summary_data(reports, providers, services):
    """
    Return list of (provider, total_consultations, total_fee)
    for each unique provider in reports.
    """
    seen         = set()
    provider_ids = []
    for r in reports:
        if r.provider_id not in seen:
            seen.add(r.provider_id)
            provider_ids.append(r.provider_id)

    summary_data = []

    for provider_id in provider_ids:
        provider = find_in_list(providers, "person_id", provider_id)
        if not provider:
            continue

        provider_records = [r for r in reports if r.provider_id == provider_id]
        consultations    = len(provider_records)

        # Sum fees for all services billed by this provider
        total_fee = 0.0
        for r in provider_records:
            service = find_in_list(services, "service_code", r.service_code)
            if service:
                total_fee += service.fee

        summary_data.append((provider, consultations, total_fee))

    return summary_data


# =============================================================================
# SECTION 1: MEMBER REPORT
# -----------------------------------------------------------------------------
# One file per member who received at least one service this week.
# Services sorted by service date (earliest first) per the spec.
# Filename: MemberName_MM-DD-YYYY.txt
# =============================================================================

def generate_all_member_reports(reports, members, providers, services):
    """Generate one report file for every member who appears in this week's reports."""
    if not reports:
        print("  No records found. No member reports generated.")
        return

    # Collect unique member IDs from this week's records
    seen       = set()
    member_ids = []
    for r in reports:
        if r.member_id not in seen:
            seen.add(r.member_id)
            member_ids.append(r.member_id)

    for member_id in member_ids:
        member = find_in_list(members, "person_id", member_id)
        if not member:
            print(f"  [WARNING] Member ID {member_id} not found in member list.")
            continue

        # Get only this member's records sorted by service date
        member_records = sorted(
            [r for r in reports if r.member_id == member_id],
            key=lambda r: r.service_date
        )
        _write_member_report(member, member_records, providers, services)


def _write_member_report(member, records, providers, services):
    """Write one member report file."""
    fname = f"{member.name.replace(' ', '_')}_{today_str()}.txt"

    with open(fname, "w") as f:
        # Member info header
        f.write(f"Member Name:    {member.name}\n")
        f.write(f"Member Number:  {member.person_id}\n")
        f.write(f"Street:         {member.street}\n")
        f.write(f"City:           {member.city}\n")
        f.write(f"State:          {member.state}\n")
        f.write(f"Zip Code:       {member.zip_code}\n\n")

        # Services section
        f.write("Services Received This Week:\n")
        f.write("-" * 50 + "\n")

        for r in records:
            provider = find_in_list(providers, "person_id",    r.provider_id)
            service  = find_in_list(services,  "service_code", r.service_code)

            provider_name = provider.name        if provider else "Unknown Provider"
            service_name  = service.service_name if service  else "Unknown Service"

            f.write(f"  Date of Service: {r.service_date}\n")
            f.write(f"  Provider Name:   {provider_name}\n")
            f.write(f"  Service Name:    {service_name}\n\n")

    print(f"  Member report written: {fname}")


# =============================================================================
# SECTION 2: PROVIDER REPORT
# -----------------------------------------------------------------------------
# One file per provider who billed at least one service this week.
# Records listed in the order received. Totals printed at the end.
# Filename: ProviderName_MM-DD-YYYY.txt
# =============================================================================

def generate_all_provider_reports(reports, members, providers, services):
    """Generate one report file for every provider who appears in this week's reports."""
    if not reports:
        print("  No records found. No provider reports generated.")
        return []

    seen         = set()
    provider_ids = []
    for r in reports:
        if r.provider_id not in seen:
            seen.add(r.provider_id)
            provider_ids.append(r.provider_id)

    summary_data = []

    for provider_id in provider_ids:
        provider = find_in_list(providers, "person_id", provider_id)
        if not provider:
            print(f"  [WARNING] Provider ID {provider_id} not found in provider list.")
            continue

        provider_records = [r for r in reports if r.provider_id == provider_id]
        consultations, fee = _write_provider_report(
            provider, provider_records, members, services
        )
        summary_data.append((provider, consultations, fee))

    return summary_data


def _write_provider_report(provider, records, members, services):
    """Write one provider report file. Returns (total_consultations, total_fee)."""
    fname = f"{provider.name.replace(' ', '_')}_{today_str()}.txt"

    total_fee           = 0.0
    total_consultations = len(records)

    with open(fname, "w") as f:
        # Provider info header
        f.write(f"Provider Name:    {provider.name}\n")
        f.write(f"Provider Number:  {provider.person_id}\n")
        f.write(f"Street:           {provider.street}\n")
        f.write(f"City:             {provider.city}\n")
        f.write(f"State:            {provider.state}\n")
        f.write(f"Zip Code:         {provider.zip_code}\n\n")

        # Services billed section
        f.write("Services Provided This Week:\n")
        f.write("-" * 50 + "\n")

        for r in records:
            member  = find_in_list(members,  "person_id",    r.member_id)
            service = find_in_list(services, "service_code", r.service_code)

            member_name  = member.name if member  else "Unknown Member"
            fee          = service.fee if service else 0.0
            total_fee   += fee

            f.write(f"  Date of Service: {r.service_date}\n")
            f.write(f"  Date Received:   {r.current_datetime}\n")
            f.write(f"  Member Name:     {member_name}\n")
            f.write(f"  Member Number:   {r.member_id}\n")
            f.write(f"  Service Code:    {r.service_code}\n")
            f.write(f"  Fee:             ${fee:.2f}\n\n")

        # Totals at the end
        f.write("-" * 50 + "\n")
        f.write(f"Total Consultations: {total_consultations}\n")
        f.write(f"Total Fee:           ${total_fee:.2f}\n")

    print(f"  Provider report written: {fname}")
    return total_consultations, total_fee


# =============================================================================
# SECTION 3: SUMMARY REPORT
# -----------------------------------------------------------------------------
# Lists every provider who billed this week with consultation count and fee.
# Grand totals printed at the bottom.
# Filename: SummaryReport_MM-DD-YYYY.txt
# =============================================================================

def generate_summary_report(reports, providers, services):
    """Build provider totals and write the summary report file."""
    if not reports:
        print("  No records found. No summary report generated.")
        return

    date         = today_str()
    fname        = f"SummaryReport_{date}.txt"
    summary_data = _build_summary_data(reports, providers, services)

    overall_providers     = len(summary_data)
    overall_consultations = sum(c for _, c, _ in summary_data)
    overall_fee           = sum(f for _, _, f in summary_data)

    with open(fname, "w") as f:
        f.write("ChocAn Weekly Summary Report\n")
        f.write(f"Date: {date}\n")
        f.write("=" * 50 + "\n\n")

        for provider, consultations, fee in summary_data:
            f.write(f"Provider:        {provider.name}\n")
            f.write(f"Provider Number: {provider.person_id}\n")
            f.write(f"Consultations:   {consultations}\n")
            f.write(f"Total Fee:       ${fee:.2f}\n\n")

        f.write("=" * 50 + "\n")
        f.write(f"Total Providers:     {overall_providers}\n")
        f.write(f"Total Consultations: {overall_consultations}\n")
        f.write(f"Overall Fee Total:   ${overall_fee:.2f}\n")

    print(f"  Summary report written: {fname}")


# =============================================================================
# SECTION 4: EFT FILE
# -----------------------------------------------------------------------------
# Provider name, number, and amount to transfer.
# Filename: EFT_MM-DD-YYYY.txt
# =============================================================================

def generate_eft_report(reports, providers, services):
    """Write the EFT payment file."""
    if not reports:
        print("  No records found. No EFT file generated.")
        return

    date         = today_str()
    fname        = f"EFT_{date}.txt"
    summary_data = _build_summary_data(reports, providers, services)

    with open(fname, "w") as f:
        f.write("ChocAn EFT Transfer File\n")
        f.write(f"Date: {date}\n")
        f.write("=" * 40 + "\n\n")

        for provider, _, fee in summary_data:
            f.write(f"Provider Name:   {provider.name}\n")
            f.write(f"Provider Number: {provider.person_id}\n")
            f.write(f"Amount:          ${fee:.2f}\n\n")

    print(f"  EFT file written: {fname}")


# =============================================================================
# SECTION 5: PROVIDER DIRECTORY
# -----------------------------------------------------------------------------
# Alphabetical list of all services, codes, and fees.
# services list is already sorted by name so we just write it top to bottom.
# Filename: ProviderDirectory.txt
# =============================================================================

def generate_provider_directory(services):
    """Write the Provider Directory file."""
    fname = "ProviderDirectory.txt"

    with open(fname, "w") as f:
        f.write("ChocAn Provider Directory\n")
        f.write("=" * 45 + "\n")
        f.write(f"{'Service Name':<22} {'Code':<10} {'Fee'}\n")
        f.write("-" * 45 + "\n")

        for s in services:
            f.write(f"{s.service_name:<22} {s.service_code:<10} ${s.fee:.2f}\n")

    print(f"  Provider Directory written: {fname}")


# =============================================================================
# SECTION 6: RUN ALL WEEKLY REPORTS
# -----------------------------------------------------------------------------
# Master function that runs all four report types in order.
# Called by manager_terminal.py option 5.
# =============================================================================

def run_weekly_accounting(reports, members, providers, services):
    """Run all weekly reports: member, provider, summary, and EFT."""
    print("\nRunning weekly accounting procedure...")
    print("-" * 50)

    if not reports:
        print("  No service records found. No reports generated.")
        return

    print("\n[1/4] Generating member reports...")
    generate_all_member_reports(reports, members, providers, services)

    print("\n[2/4] Generating provider reports...")
    generate_all_provider_reports(reports, members, providers, services)

    print("\n[3/4] Generating summary report...")
    generate_summary_report(reports, providers, services)

    print("\n[4/4] Generating EFT file...")
    generate_eft_report(reports, providers, services)

    print("\nWeekly accounting complete.")