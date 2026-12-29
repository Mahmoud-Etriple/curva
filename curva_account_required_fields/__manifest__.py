{
    "name": "Curva Account Required Partner & Analytic",
    "summary": "Make partner and/or analytic distribution mandatory on journal items per account",
    "description": """
Adds two options on the account form (Required Partner, Required Analytic).
When a journal entry is posted, every line using an account with one of these
options must have a partner and/or an analytic distribution, otherwise posting
is blocked with a clear message listing the faulty lines.
    """,
    "author": "Curva",
    "license": "LGPL-3",
    "category": "Accounting",
    "version": "18.0.1.0.0",
    "depends": ["account", "analytic"],
    "data": [
        "views/account_account_views.xml",
    ],
    "installable": True,
    "application": False,
}
