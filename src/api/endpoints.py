"""All paths of the apps: API endpoints and web pages. No other file may contain a path.

Every app gets its own section, with its code in the class names. For an app "Bank":

    BANK_API_BASE = "/api/bank"

    class BankAuth:
        LOGIN = "/auth/login"  # API-BANK-01

    class BankPages:
        LOGIN = "/bank/login"
"""
