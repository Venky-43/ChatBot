def validate_sql(sql):
    if not sql.upper().startswith("SELECT"):
        return False, "Only SELECT allowed"
    return True, ""

def sanitise_sql(sql):
    return sql.strip().rstrip(";")