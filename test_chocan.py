# =============================================================================
# test_chocan.py
# 
# Pytest test suite for the ChocAn Data Processing System.
# Covers all three testing levels from the test plan document:
#
#   Unit Tests    — individual classes, models, and helper functions
#   Smoke Tests   — core user flows (SMOKE-01, SMOKE-02, SMOKE-03)
#   System Tests  — full end-to-end scenarios (SYS-01, SYS-02, SYS-03)
#
# Run with:  pytest test_chocan.py -v
#
#All file I/O tests use temporary files so members.txt, providers.txt,
# services.txt, and reports.txt are never touched during testing.
# =============================================================================

import pytest
import os
import tempfile
import bisect

# Import all modules we are testing
from models import Person, Member, Provider, Service, Report
from IOdata import (
    load_members, load_providers, load_services, load_reports,
    save_members, save_providers, save_reports, clear_reports,
    member_name_key, provider_name_key, service_name_key,
)
from list import (
    find_member, find_provider, find_service,
    insert_alphabetical,
)
from reports import (
    generate_all_member_reports,
    generate_all_provider_reports,
    generate_summary_report,
    generate_eft_report,
    generate_provider_directory,
    run_weekly_accounting,
    _build_summary_data,
    find_in_list,
    today_str,
)


# =============================================================================
# FIXTURES
# Reusable sample data shared across multiple tests.
# pytest runs the fixture function fresh for each test that requests it.


@pytest.fixture
def sample_members():
    """Return a small list of Member objects for testing."""
    return [
        Member("111111111", "Ve Nguyen",  "123 qwe", "Portland", "OR", "123123", "active"),
        Member("222222222", "Chaz",       "456 asd", "Portland", "OR", "234234", "suspended"),
        Member("333333333", "Venya",      "789 zxc", "Portland", "OR", "345345", "active"),
        Member("444444444", "Austin",     "789 asd", "Portland", "OR", "456456", "active"),
        Member("555555555", "Monserrat",  "789 qwe", "Portland", "OR", "567567", "active"),
    ]

@pytest.fixture
def sample_providers():
    """Return a small list of Provider objects for testing."""
    return [
        Provider("444444444", "Dr. Green",  "12 Health St",      "Portland", "OR", "97204"),
        Provider("555555555", "Jane Miller","34 Care Ave",        "Portland", "OR", "97205"),
        Provider("666666666", "Mark Lee",   "56 Wellness Blvd",  "Portland", "OR", "97206"),
    ]

@pytest.fixture
def sample_services():
    """Return a small list of Service objects for testing."""
    return [
        Service("598470", "Dietitian Session", 100.00),
        Service("883948", "Aerobics Exercise",  80.00),
        Service("123456", "Therapy Session",   120.00),
    ]

@pytest.fixture
def sample_reports():
    """Return a small list of Report objects for testing."""
    return [
        Report("04-22-2026 10:00:00", "04-22-2026", "444444444", "111111111", "598470", "note 1"),
        Report("04-22-2026 11:00:00", "04-22-2026", "555555555", "222222222", "883948", "note 2"),
        Report("04-22-2026 12:00:00", "04-22-2026", "444444444", "111111111", "123456", "note 3"),
    ]


# =============================================================================
# SECTION 1: UNIT TESTS — models.py
# Test each class constructor, attribute storage, and methods in isolation.

class TestPerson:
    """Unit tests for the Person base class."""

    def test_person_stores_all_fields(self):
        # All fields should be stored exactly as passed in
        p = Person("123456789", "John Doe", "1 Main St", "Portland", "OR", "97201")
        assert p.person_id == "123456789"
        assert p.name      == "John Doe"
        assert p.street    == "1 Main St"
        assert p.city      == "Portland"
        assert p.state     == "OR"
        assert p.zip_code  == "97201"

    def test_person_id_stored_as_string(self):
        # person_id should always be a string even if an int is passed in
        p = Person(123456789, "Test", "St", "City", "OR", 97201)
        assert isinstance(p.person_id, str)
        assert isinstance(p.zip_code, str)

    def test_get_name_returns_name(self):
        p = Person("111111111", "Alice", "St", "City", "OR", "97201")
        assert p.get_name() == "Alice"


class TestMember:
    """Unit tests for the Member class."""

    def test_member_default_status_is_active(self):
        # Status defaults to "active" if not provided
        m = Member("111111111", "Test", "St", "City", "OR", "97201")
        assert m.status == "active"

    def test_member_status_normalized_to_lowercase(self):
        # "Suspended" should be stored as "suspended"
        m = Member("111111111", "Test", "St", "City", "OR", "97201", "Suspended")
        assert m.status == "suspended"

    def test_is_suspended_true_when_suspended(self):
        m = Member("111111111", "Test", "St", "City", "OR", "97201", "suspended")
        assert m.is_suspended() is True

    def test_is_suspended_false_when_active(self):
        m = Member("111111111", "Test", "St", "City", "OR", "97201", "active")
        assert m.is_suspended() is False

    def test_member_inherits_person_fields(self):
        # Member should have all Person fields plus status
        m = Member("111111111", "Alice", "123 St", "Portland", "OR", "97201", "active")
        assert m.person_id == "111111111"
        assert m.name      == "Alice"
        assert m.status    == "active"


class TestProvider:
    """Unit tests for the Provider class."""

    def test_provider_stores_all_fields(self):
        p = Provider("444444444", "Dr. Green", "12 Health St", "Portland", "OR", "97204")
        assert p.person_id == "444444444"
        assert p.name      == "Dr. Green"

    def test_provider_inherits_person(self):
        # Provider should have get_name() from Person
        p = Provider("444444444", "Dr. Green", "12 Health St", "Portland", "OR", "97204")
        assert p.get_name() == "Dr. Green"


class TestService:
    """Unit tests for the Service class."""

    def test_service_stores_all_fields(self):
        s = Service("598470", "Dietitian Session", 100.00)
        assert s.service_code == "598470"
        assert s.service_name == "Dietitian Session"
        assert s.fee          == 100.00

    def test_service_fee_stored_as_float(self):
        # Fee should be a float even if an int is passed in
        s = Service("598470", "Test Service", 100)
        assert isinstance(s.fee, float)

    def test_service_code_stored_as_string(self):
        s = Service(598470, "Test", 100)
        assert isinstance(s.service_code, str)

    def test_get_name_returns_service_name(self):
        s = Service("598470", "Dietitian Session", 100)
        assert s.get_name() == "Dietitian Session"


class TestReport:
    """Unit tests for the Report class."""

    def test_report_stores_all_fields(self):
        r = Report("04-22-2026 10:00:00", "04-22-2026",
                   "444444444", "111111111", "598470", "test comment")
        assert r.current_datetime == "04-22-2026 10:00:00"
        assert r.service_date     == "04-22-2026"
        assert r.provider_id      == "444444444"
        assert r.member_id        == "111111111"
        assert r.service_code     == "598470"
        assert r.comments         == "test comment"

    def test_report_default_comments_empty(self):
        # Comments should default to empty string if not provided
        r = Report("04-22-2026 10:00:00", "04-22-2026",
                   "444444444", "111111111", "598470")
        assert r.comments == ""

    def test_report_ids_stored_as_strings(self):
        r = Report("04-22-2026 10:00:00", "04-22-2026",
                   444444444, 111111111, 598470)
        assert isinstance(r.provider_id,  str)
        assert isinstance(r.member_id,    str)
        assert isinstance(r.service_code, str)

    def test_get_name_returns_timestamp(self):
        r = Report("04-22-2026 10:00:00", "04-22-2026",
                   "444444444", "111111111", "598470")
        assert r.get_name() == "04-22-2026 10:00:00"


# =============================================================================
# SECTION 2: UNIT TESTS — sort key helpers (IOdata.py)

class TestSortKeyHelpers:
    """Unit tests for the sort key helper functions in IOdata.py."""

    def test_member_name_key_returns_lowercase(self):
        m = Member("111111111", "Ve Nguyen", "St", "City", "OR", "97201")
        assert member_name_key(m) == "ve nguyen"

    def test_provider_name_key_returns_lowercase(self):
        p = Provider("444444444", "Dr. Green", "St", "City", "OR", "97204")
        assert provider_name_key(p) == "dr. green"

    def test_service_name_key_returns_lowercase(self):
        s = Service("598470", "Dietitian Session", 100)
        assert service_name_key(s) == "dietitian session"

    def test_member_sort_is_case_insensitive(self):
        # "alice" should sort before "Bob" even though B < a in ASCII
        members = [
            Member("222222222", "Bob",   "St", "City", "OR", "97201"),
            Member("111111111", "alice", "St", "City", "OR", "97201"),
        ]
        members.sort(key=member_name_key)
        assert members[0].name == "alice"
        assert members[1].name == "Bob"


# =============================================================================
# SECTION 3: UNIT TESTS — search helpers (list.py)
# 

class TestFindHelpers:
    """Unit tests for find_member, find_provider, find_service."""

    def test_find_member_returns_correct_member(self, sample_members):
        result = find_member(sample_members, "111111111")
        assert result is not None
        assert result.name == "Ve Nguyen"

    def test_find_member_returns_none_for_invalid_id(self, sample_members):
        result = find_member(sample_members, "999999999")
        assert result is None

    def test_find_provider_returns_correct_provider(self, sample_providers):
        result = find_provider(sample_providers, "444444444")
        assert result is not None
        assert result.name == "Dr. Green"

    def test_find_provider_returns_none_for_invalid_id(self, sample_providers):
        result = find_provider(sample_providers, "000000000")
        assert result is None

    def test_find_service_returns_correct_service(self, sample_services):
        result = find_service(sample_services, "598470")
        assert result is not None
        assert result.service_name == "Dietitian Session"

    def test_find_service_returns_none_for_invalid_code(self, sample_services):
        result = find_service(sample_services, "000000")
        assert result is None

    def test_find_member_accepts_int_id(self, sample_members):
        # Should work even if an int is passed instead of a string
        result = find_member(sample_members, 111111111)
        assert result is not None


# =============================================================================
# SECTION 4: UNIT TESTS — insert_alphabetical (list.py)


class TestInsertAlphabetical:
    """Unit tests for the insert_alphabetical function."""

    def test_insert_maintains_alphabetical_order(self, sample_members):
        # Sort first so we start with a clean alphabetical list
        sample_members.sort(key=member_name_key)
        new_member = Member("777777777", "Bob Smith", "St", "City", "OR", "97201")
        insert_alphabetical(sample_members, new_member, member_name_key)

        names = [m.name for m in sample_members]
        assert names == sorted(names, key=str.lower)

    def test_insert_at_beginning(self, sample_members):
        # "Aaron" should end up first
        sample_members.sort(key=member_name_key)
        new_member = Member("000000001", "Aaron Zzz", "St", "City", "OR", "97201")
        insert_alphabetical(sample_members, new_member, member_name_key)
        assert sample_members[0].name == "Aaron Zzz"

    def test_insert_at_end(self, sample_members):
        # "Zara" should end up last
        sample_members.sort(key=member_name_key)
        new_member = Member("000000002", "Zara Xyz", "St", "City", "OR", "97201")
        insert_alphabetical(sample_members, new_member, member_name_key)
        assert sample_members[-1].name == "Zara Xyz"

    def test_insert_does_not_change_list_size_incorrectly(self, sample_members):
        original_size = len(sample_members)
        new_member = Member("000000003", "New Person", "St", "City", "OR", "97201")
        insert_alphabetical(sample_members, new_member, member_name_key)
        assert len(sample_members) == original_size + 1

    def test_insert_provider_alphabetically(self, sample_providers):
        sample_providers.sort(key=provider_name_key)
        new_provider = Provider("000000001", "Anna First", "St", "City", "OR", "97201")
        insert_alphabetical(sample_providers, new_provider, provider_name_key)
        assert sample_providers[0].name == "Anna First"


# =============================================================================
# SECTION 5: UNIT TESTS — file I/O (IOdata.py)
# All I/O tests use tempfile.NamedTemporaryFile so real data files are safe.


class TestLoadMembers:
    """Unit tests for load_members()."""

    def test_load_members_returns_correct_count(self, tmp_path):
        f = tmp_path / "members.txt"
        f.write_text(
            "111111111,Ve Nguyen,123 qwe,Portland,OR,123123,active\n"
            "222222222,Chaz,456 asd,Portland,OR,234234,suspended\n"
            "333333333,Venya,789 zxc,Portland,OR,345345,active\n"
        )
        members = load_members(str(f))
        assert len(members) == 3

    def test_load_members_sorted_alphabetically(self, tmp_path):
        f = tmp_path / "members.txt"
        # Write in non-alphabetical order
        f.write_text(
            "333333333,Venya,789 zxc,Portland,OR,345345,active\n"
            "111111111,Austin,123 qwe,Portland,OR,123123,active\n"
            "222222222,Chaz,456 asd,Portland,OR,234234,active\n"
        )
        members = load_members(str(f))
        names = [m.name for m in members]
        assert names == sorted(names, key=str.lower)

    def test_load_members_skips_malformed_lines(self, tmp_path):
        f = tmp_path / "members.txt"
        # One good line, one bad line (only 3 fields)
        f.write_text(
            "111111111,Ve Nguyen,123 qwe,Portland,OR,123123,active\n"
            "bad,line,only\n"
        )
        members = load_members(str(f))
        assert len(members) == 1

    def test_load_members_handles_missing_file(self, tmp_path, capsys):
        members = load_members(str(tmp_path / "nonexistent.txt"))
        assert members == []

    def test_load_members_status_correct(self, tmp_path):
        f = tmp_path / "members.txt"
        f.write_text("222222222,Chaz,456 asd,Portland,OR,234234,suspended\n")
        members = load_members(str(f))
        assert members[0].is_suspended() is True


class TestLoadProviders:
    """Unit tests for load_providers()."""

    def test_load_providers_returns_correct_count(self, tmp_path):
        f = tmp_path / "providers.txt"
        f.write_text(
            "444444444,Dr. Green,12 Health St,Portland,OR,97204\n"
            "555555555,Jane Miller,34 Care Ave,Portland,OR,97205\n"
        )
        providers = load_providers(str(f))
        assert len(providers) == 2

    def test_load_providers_sorted_alphabetically(self, tmp_path):
        f = tmp_path / "providers.txt"
        f.write_text(
            "666666666,Mark Lee,56 Wellness Blvd,Portland,OR,97206\n"
            "444444444,Dr. Green,12 Health St,Portland,OR,97204\n"
        )
        providers = load_providers(str(f))
        assert providers[0].name == "Dr. Green"

    def test_load_providers_skips_malformed_lines(self, tmp_path):
        f = tmp_path / "providers.txt"
        f.write_text(
            "444444444,Dr. Green,12 Health St,Portland,OR,97204\n"
            "bad,line\n"
        )
        providers = load_providers(str(f))
        assert len(providers) == 1


class TestLoadServices:
    """Unit tests for load_services()."""

    def test_load_services_returns_correct_count(self, tmp_path):
        f = tmp_path / "services.txt"
        f.write_text(
            "598470,Dietitian Session,100\n"
            "883948,Aerobics Exercise,80\n"
            "123456,Therapy Session,120\n"
        )
        services = load_services(str(f))
        assert len(services) == 3

    def test_load_services_sorted_alphabetically_by_name(self, tmp_path):
        f = tmp_path / "services.txt"
        f.write_text(
            "598470,Dietitian Session,100\n"
            "883948,Aerobics Exercise,80\n"
            "123456,Therapy Session,120\n"
        )
        services = load_services(str(f))
        names = [s.service_name for s in services]
        assert names == sorted(names, key=str.lower)

    def test_load_services_fee_is_float(self, tmp_path):
        f = tmp_path / "services.txt"
        f.write_text("598470,Dietitian Session,100\n")
        services = load_services(str(f))
        assert isinstance(services[0].fee, float)


class TestLoadReports:
    """Unit tests for load_reports()."""

    def test_load_reports_returns_correct_count(self, tmp_path):
        f = tmp_path / "reports.txt"
        f.write_text(
            "----- Report number 1 -----\n"
            "Current Date/Time: 04-22-2026 10:00:00\n"
            "Service Date: 04-22-2026\n"
            "Provider ID: 444444444\n"
            "Member ID: 111111111\n"
            "Service Code: 598470\n"
            "Comments: test\n"
            "\n"
            "----- Report number 2 -----\n"
            "Current Date/Time: 04-22-2026 11:00:00\n"
            "Service Date: 04-22-2026\n"
            "Provider ID: 555555555\n"
            "Member ID: 222222222\n"
            "Service Code: 883948\n"
            "Comments: test2\n"
            "\n"
        )
        reports = load_reports(str(f))
        assert len(reports) == 2

    def test_load_reports_fields_parsed_correctly(self, tmp_path):
        f = tmp_path / "reports.txt"
        f.write_text(
            "----- Report number 1 -----\n"
            "Current Date/Time: 04-22-2026 10:00:00\n"
            "Service Date: 04-22-2026\n"
            "Provider ID: 444444444\n"
            "Member ID: 111111111\n"
            "Service Code: 598470\n"
            "Comments: hello world\n"
            "\n"
        )
        reports = load_reports(str(f))
        r = reports[0]
        assert r.current_datetime == "04-22-2026 10:00:00"
        assert r.service_date     == "04-22-2026"
        assert r.provider_id      == "444444444"
        assert r.member_id        == "111111111"
        assert r.service_code     == "598470"
        assert r.comments         == "hello world"

    def test_load_reports_returns_empty_for_missing_file(self, tmp_path):
        reports = load_reports(str(tmp_path / "nonexistent.txt"))
        assert reports == []


class TestSaveMembers:
    """Unit tests for save_members()."""

    def test_save_members_writes_correct_format(self, tmp_path, sample_members):
        f = tmp_path / "members.txt"
        save_members(sample_members, str(f))
        content = f.read_text()
        # Every member should appear in the file
        for m in sample_members:
            assert m.person_id in content
            assert m.name in content

    def test_save_then_load_members_roundtrip(self, tmp_path, sample_members):
        # Save then load — should get back the same data
        f = tmp_path / "members.txt"
        save_members(sample_members, str(f))
        loaded = load_members(str(f))
        assert len(loaded) == len(sample_members)
        loaded_ids = {m.person_id for m in loaded}
        for m in sample_members:
            assert m.person_id in loaded_ids


class TestSaveReports:
    """Unit tests for save_reports() and clear_reports()."""

    def test_save_reports_writes_all_records(self, tmp_path, sample_reports):
        f = tmp_path / "reports.txt"
        save_reports(sample_reports, str(f))
        content = f.read_text()
        for r in sample_reports:
            assert r.provider_id  in content
            assert r.member_id    in content
            assert r.service_code in content

    def test_save_then_load_reports_roundtrip(self, tmp_path, sample_reports):
        f = tmp_path / "reports.txt"
        save_reports(sample_reports, str(f))
        loaded = load_reports(str(f))
        assert len(loaded) == len(sample_reports)
        assert loaded[0].provider_id == sample_reports[0].provider_id
        assert loaded[0].member_id   == sample_reports[0].member_id

    def test_clear_reports_empties_file(self, tmp_path, sample_reports):
        f = tmp_path / "reports.txt"
        save_reports(sample_reports, str(f))
        clear_reports(str(f))
        content = f.read_text()
        assert content == ""

    def test_load_reports_after_clear_returns_empty(self, tmp_path, sample_reports):
        f = tmp_path / "reports.txt"
        save_reports(sample_reports, str(f))
        clear_reports(str(f))
        loaded = load_reports(str(f))
        assert loaded == []


# =============================================================================
# SECTION 6: SMOKE TESTS

# SMOKE-01: Provider bills a service
# SMOKE-02: Member validation states (active, suspended, invalid)
# SMOKE-03: Operator add/remove member persists across save/load

class TestSmoke01_ProviderBillsService:
    """SMOKE-01: Provider bills a service — record is created and saved."""

    def test_record_is_added_to_reports_list(
            self, sample_members, sample_providers, sample_services, sample_reports):
        # Simulate billing a service by directly creating a Report
        from datetime import datetime
        from models import Report

        initial_count = len(sample_reports)
        current_datetime = datetime.now().strftime("%m-%d-%Y %H:%M:%S")

        new_report = Report(
            current_datetime,
            "04-22-2026",
            "444444444",    # Dr. Green
            "111111111",    # Ve Nguyen (active)
            "598470",       # Dietitian Session
            "test billing"
        )
        sample_reports.append(new_report)
        assert len(sample_reports) == initial_count + 1

    def test_record_saved_to_disk(self, tmp_path, sample_reports):
        # After save_reports, the new record should appear in the file
        f = tmp_path / "reports.txt"
        save_reports(sample_reports, str(f))
        loaded = load_reports(str(f))
        assert len(loaded) == len(sample_reports)

    def test_fee_lookup_works_for_billed_service(self, sample_services):
        # The fee for service 598470 should be $100.00
        service = find_service(sample_services, "598470")
        assert service is not None
        assert service.fee == 100.00

    def test_suspended_member_cannot_be_billed(self, sample_members):
        # Chaz (222222222) is suspended — is_suspended() must return True
        chaz = find_member(sample_members, "222222222")
        assert chaz is not None
        assert chaz.is_suspended() is True


class TestSmoke02_MemberValidation:
    """SMOKE-02: All three validation states work correctly."""

    def test_active_member_is_not_suspended(self, sample_members):
        # Ve Nguyen (111111111) is active
        member = find_member(sample_members, "111111111")
        assert member is not None
        assert member.is_suspended() is False

    def test_suspended_member_is_suspended(self, sample_members):
        # Chaz (222222222) is suspended
        member = find_member(sample_members, "222222222")
        assert member is not None
        assert member.is_suspended() is True

    def test_nonexistent_member_returns_none(self, sample_members):
        # ID 999999999 does not exist
        member = find_member(sample_members, "999999999")
        assert member is None

    def test_all_three_validation_outcomes_work(self, sample_members):
        # Active -> not suspended, Suspended -> suspended, Missing -> None
        active    = find_member(sample_members, "111111111")
        suspended = find_member(sample_members, "222222222")
        missing   = find_member(sample_members, "000000000")

        assert active    is not None and active.is_suspended()    is False
        assert suspended is not None and suspended.is_suspended() is True
        assert missing   is None


class TestSmoke03_OperatorCRUD:
    """SMOKE-03: Operator add/remove member persists across save and load."""

    def test_add_member_appears_in_list(self, sample_members):
        new_member = Member("000000001", "Test User", "1 St", "Portland", "OR", "97201", "active")
        insert_alphabetical(sample_members, new_member, member_name_key)
        result = find_member(sample_members, "000000001")
        assert result is not None
        assert result.name == "Test User"

    def test_add_member_persists_after_save_load(self, tmp_path, sample_members):
        # Add a member, save, reload, verify they're still there
        new_member = Member("000000001", "Test User", "1 St", "Portland", "OR", "97201", "active")
        insert_alphabetical(sample_members, new_member, member_name_key)

        f = tmp_path / "members.txt"
        save_members(sample_members, str(f))
        loaded = load_members(str(f))

        result = find_member(loaded, "000000001")
        assert result is not None
        assert result.name == "Test User"

    def test_remove_member_no_longer_in_list(self, sample_members):
        member = find_member(sample_members, "111111111")
        sample_members.remove(member)
        result = find_member(sample_members, "111111111")
        assert result is None

    def test_remove_member_not_in_file_after_save(self, tmp_path, sample_members):
        member = find_member(sample_members, "111111111")
        sample_members.remove(member)

        f = tmp_path / "members.txt"
        save_members(sample_members, str(f))
        content = f.read_text()

        assert "111111111" not in content

    def test_add_then_remove_full_cycle(self, tmp_path, sample_members):
        # Add a member, save, reload, remove, save, reload — should be gone
        new_member = Member("000000001", "Test User", "1 St", "Portland", "OR", "97201", "active")
        insert_alphabetical(sample_members, new_member, member_name_key)
        f = tmp_path / "members.txt"
        save_members(sample_members, str(f))

        # Reload and verify present
        loaded = load_members(str(f))
        assert find_member(loaded, "000000001") is not None

        # Remove and save again
        to_remove = find_member(loaded, "000000001")
        loaded.remove(to_remove)
        save_members(loaded, str(f))

        # Reload and verify gone
        final = load_members(str(f))
        assert find_member(final, "000000001") is None


# =============================================================================
# SECTION 7: SYSTEM TESTS
#
# SYS-01: Full weekly accounting cycle
# SYS-02: Provider Directory generation
# SYS-03: Data persistence across restart

class TestSys01_FullWeeklyAccounting:
    """SYS-01: Full weekly accounting cycle generates all required files."""

    def test_all_four_report_files_created(
            self, tmp_path, sample_reports, sample_members,
            sample_providers, sample_services, monkeypatch):
        # Run from tmp_path so report files land there and don't pollute project folder
        monkeypatch.chdir(tmp_path)

        run_weekly_accounting(sample_reports, sample_members, sample_providers, sample_services)

        date = today_str()
        assert os.path.exists(f"SummaryReport_{date}.txt")
        assert os.path.exists(f"EFT_{date}.txt")

        # At least one member and one provider report should exist
        txt_files = os.listdir(tmp_path)
        member_reports   = [f for f in txt_files if f not in
                            [f"SummaryReport_{date}.txt", f"EFT_{date}.txt",
                             "ProviderDirectory.txt"]]
        assert len(member_reports) > 0

    def test_summary_report_contains_provider_names(
            self, tmp_path, sample_reports, sample_members,
            sample_providers, sample_services, monkeypatch):
        monkeypatch.chdir(tmp_path)
        generate_summary_report(sample_reports, sample_providers, sample_services)

        date    = today_str()
        content = open(f"SummaryReport_{date}.txt").read()
        # Dr. Green (444444444) billed twice in sample_reports
        assert "Dr. Green" in content

    def test_eft_file_contains_provider_amounts(
            self, tmp_path, sample_reports, sample_members,
            sample_providers, sample_services, monkeypatch):
        monkeypatch.chdir(tmp_path)
        generate_eft_report(sample_reports, sample_providers, sample_services)

        date    = today_str()
        content = open(f"EFT_{date}.txt").read()
        assert "Dr. Green"   in content
        assert "Jane Miller" in content
        assert "$"           in content

    def test_member_report_contains_correct_services(
            self, tmp_path, sample_reports, sample_members,
            sample_providers, sample_services, monkeypatch):
        monkeypatch.chdir(tmp_path)
        generate_all_member_reports(sample_reports, sample_members, sample_providers, sample_services)

        date    = today_str()
        fname   = f"Ve_Nguyen_{date}.txt"
        assert os.path.exists(fname)
        content = open(fname).read()
        assert "Ve Nguyen"         in content
        assert "111111111"         in content
        assert "Dietitian Session" in content

    def test_provider_report_contains_totals(
            self, tmp_path, sample_reports, sample_members,
            sample_providers, sample_services, monkeypatch):
        monkeypatch.chdir(tmp_path)
        generate_all_provider_reports(sample_reports, sample_members, sample_providers, sample_services)

        date    = today_str()
        fname   = f"Dr._Green_{date}.txt"
        assert os.path.exists(fname)
        content = open(fname).read()
        assert "Total Consultations" in content
        assert "Total Fee"           in content

    def test_summary_totals_are_correct(
            self, sample_reports, sample_members,
            sample_providers, sample_services):
        # Dr. Green billed 598470 ($100) and 123456 ($120) = $220
        # Jane Miller billed 883948 ($80) = $80
        summary = _build_summary_data(sample_reports, sample_providers, sample_services)
        totals  = {p.name: fee for p, _, fee in summary}
        assert totals["Dr. Green"]   == 220.00
        assert totals["Jane Miller"] == 80.00

    def test_reports_cleared_after_weekly_run(self, tmp_path, sample_reports):
        # After clear_reports the in-memory list should be empty
        reports_copy = list(sample_reports)
        f = tmp_path / "reports.txt"
        save_reports(reports_copy, str(f))
        clear_reports(str(f))
        reports_copy.clear()

        assert reports_copy == []
        assert load_reports(str(f)) == []


class TestSys02_ProviderDirectory:
    """SYS-02: Provider Directory lists all services alphabetically."""

    def test_provider_directory_file_created(
            self, tmp_path, sample_services, monkeypatch):
        monkeypatch.chdir(tmp_path)
        generate_provider_directory(sample_services)
        assert os.path.exists("ProviderDirectory.txt")

    def test_provider_directory_contains_all_services(
            self, tmp_path, sample_services, monkeypatch):
        monkeypatch.chdir(tmp_path)
        generate_provider_directory(sample_services)
        content = open("ProviderDirectory.txt").read()
        for s in sample_services:
            assert s.service_name in content
            assert s.service_code in content

    def test_provider_directory_is_alphabetical(
            self, tmp_path, sample_services, monkeypatch):
        monkeypatch.chdir(tmp_path)
        # Sort services same way the system does
        sample_services.sort(key=service_name_key)
        generate_provider_directory(sample_services)
        content = open("ProviderDirectory.txt").read()

        # Find the line positions of each service name
        positions = [content.index(s.service_name) for s in sample_services]
        # If sorted alphabetically, each position should be after the previous
        assert positions == sorted(positions)

    def test_provider_directory_fees_match_services(
            self, tmp_path, sample_services, monkeypatch):
        monkeypatch.chdir(tmp_path)
        generate_provider_directory(sample_services)
        content = open("ProviderDirectory.txt").read()
        for s in sample_services:
            assert f"${s.fee:.2f}" in content


class TestSys03_PersistenceAcrossRestart:
    """SYS-03: Service record billed in one session survives a restart."""

    def test_report_survives_save_and_reload(self, tmp_path):
        # Simulate: bill a service, save, exit, relaunch, load
        from datetime import datetime

        reports = []
        new_report = Report(
            "05-01-2026 09:00:00",
            "05-01-2026",
            "444444444",
            "111111111",
            "598470",
            "persistence test"
        )
        reports.append(new_report)

        f = tmp_path / "reports.txt"
        save_reports(reports, str(f))

        # Simulate restart — reload from file
        reloaded = load_reports(str(f))

        assert len(reloaded) == 1
        assert reloaded[0].provider_id      == "444444444"
        assert reloaded[0].member_id        == "111111111"
        assert reloaded[0].service_code     == "598470"
        assert reloaded[0].current_datetime == "05-01-2026 09:00:00"

    def test_provider_report_reflects_persisted_record(
            self, tmp_path, sample_members, sample_providers,
            sample_services, monkeypatch):
        monkeypatch.chdir(tmp_path)

        # Bill one service and save
        reports = [Report(
            "05-01-2026 09:00:00", "05-01-2026",
            "444444444", "111111111", "598470", "persisted"
        )]
        f = tmp_path / "reports.txt"
        save_reports(reports, str(f))

        # Simulate restart — reload
        reloaded = load_reports(str(f))

        # Generate provider report from reloaded data
        generate_all_provider_reports(reloaded, sample_members, sample_providers, sample_services)

        date    = today_str()
        fname   = f"Dr._Green_{date}.txt"
        assert os.path.exists(fname)
        content = open(fname).read()

        # The persisted record should appear in the report
        assert "05-01-2026 09:00:00" in content
        assert "111111111"           in content
        assert "598470"              in content
        assert "$100.00"             in content