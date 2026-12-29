from odoo import api, fields, models


class AccountMoveLine(models.Model):
    _inherit = "account.move.line"

    # Allows a line to bypass the required partner/analytic check on posting
    force_confirm_missing_fields = fields.Boolean(
        string="Force Confirm Missing Fields",
        default=False,
        help="If checked, allows saving without required partner/analytic fields",
    )

    def _get_partner_from_analytic_distribution(self):
        """Get partner from the first analytic account of the distribution, if any."""
        if self.analytic_distribution:
            # analytic_distribution is a JSON field like {"<analytic_id>[,<id>...]": percentage}
            analytic_keys = list(self.analytic_distribution.keys())
            if analytic_keys:
                first_analytic_id = int(str(analytic_keys[0]).split(",")[0])
                analytic_account = self.env["account.analytic.account"].browse(first_analytic_id)
                if analytic_account.exists() and analytic_account.partner_id:
                    return analytic_account.partner_id
        return False

    @api.onchange("analytic_distribution")
    def _onchange_analytic_distribution(self):
        """Auto-set partner from analytic distribution if needed."""
        if self.analytic_distribution and not self.partner_id:
            partner_from_analytic = self._get_partner_from_analytic_distribution()
            if partner_from_analytic:
                self.partner_id = partner_from_analytic
