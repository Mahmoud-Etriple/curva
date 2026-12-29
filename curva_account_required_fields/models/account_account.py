from odoo import fields, models


class AccountAccount(models.Model):
    _inherit = "account.account"

    is_required_partner = fields.Boolean(string="Required Partner")
    is_required_analytic = fields.Boolean(string="Required Analytic")
