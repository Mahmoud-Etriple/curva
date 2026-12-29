from odoo import _, models
from odoo.exceptions import ValidationError


class AccountMove(models.Model):
    _inherit = "account.move"

    def _post(self, soft=True):
        """Block posting when a line misses a partner/analytic required by its account."""
        for move in self:
            lines_with_errors = []
            for line in move.line_ids:
                if line.account_id and not line.force_confirm_missing_fields:
                    errors = []
                    if line.account_id.is_required_partner and not line.partner_id:
                        errors.append(_("Partner required"))
                    if line.account_id.is_required_analytic and not line.analytic_distribution:
                        errors.append(_("Analytic distribution required"))
                    if errors:
                        lines_with_errors.append(
                            _('Account "%(account)s": %(errors)s',
                              account=line.account_id.display_name,
                              errors=", ".join(errors))
                        )
            if lines_with_errors:
                raise ValidationError(
                    _('Cannot post journal entry "%(move)s". Missing required fields:\n%(lines)s',
                      move=move.name or _("New"),
                      lines="\n".join("• " + error for error in lines_with_errors))
                )
        return super()._post(soft=soft)
