from models import Member, Provider, Service

# ──────────────────────────────────────────────
#  Sort key helpers
# ──────────────────────────────────────────────

def member_name_key(m):
    return m.name.lower()

def provider_name_key(p):
    return p.name.lower()

def service_name_key(s):
    return s.service_name.lower()


# ──────────────────────────────────────────────
#  Data loading / saving
# ──────────────────────────────────────────────

def load_members(filename="members.txt"):
    members = []
    try:
        with open(filename, "r") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = [p.strip() for p in line.split(",")]
                if len(parts) != 7:
                    continue
                members.append(Member(*parts))
    except FileNotFoundError:
        print(f"Error: could not find {filename}")
    members.sort(key=member_name_key)
    return members


def load_providers(filename="providers.txt"):
    providers = []
    try:
        with open(filename, "r") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = [p.strip() for p in line.split(",")]
                if len(parts) != 6:
                    continue
                providers.append(Provider(*parts))
    except FileNotFoundError:
        print(f"Error: could not find {filename}")
    providers.sort(key=provider_name_key)
    return providers


def load_services(filename="services.txt"):
    services = []
    try:
        with open(filename, "r") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = [p.strip() for p in line.split(",")]
                if len(parts) != 3:
                    continue
                services.append(Service(parts[0], parts[1], float(parts[2])))
    except FileNotFoundError:
        print(f"Error: could not find {filename}")
    services.sort(key=service_name_key)
    return services


def save_members(members, filename="members.txt"):
    with open(filename, "w") as f:
        for m in members:
            f.write(f"{m.person_id},{m.name},{m.street},{m.city},{m.state},{m.zip_code},{m.status}\n")


def save_providers(providers, filename="providers.txt"):
    with open(filename, "w") as f:
        for p in providers:
            f.write(f"{p.person_id},{p.name},{p.street},{p.city},{p.state},{p.zip_code}\n")