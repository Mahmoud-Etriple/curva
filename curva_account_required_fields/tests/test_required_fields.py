from odoo.exceptions import ValidationError
from odoo.tests import tagged

from odoo.addons.account.tests.common import AccountTestInvoicingCommon


@tagged("post_install", "-at_install")
class TestRequiredPartnerAnalytic(AccountTestInvoicingCommon):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.account_req = cls.company_data["default_account_expense"].copy({"code": "999901"})
        cls.account_free = cls.company_data["default_account_revenue"]
        plan = cls.env["account.analytic.plan"].create({"name": "Test Plan"})
        cls.analytic = cls.env["account.analytic.account"].create({
            "name": "Project X", "plan_id": plan.id, "partner_id": cls.partner_a.id,
        })

    def _make_move(self, partner=False, analytic=False, force=False):
        return self.env["account.move"].create({
            "move_type": "entry",
            "line_ids": [
                (0, 0, {
                    "account_id": self.account_req.id, "debit": 100.0,
                    "partner_id": partner and partner.id,
                    "analytic_distribution": analytic and {str(analytic.id): 100},
                    "force_confirm_missing_fields": force,
                }),
                (0, 0, {"account_id": self.account_free.id, "credit": 100.0}),
            ],
        })

    def test_no_requirement_posts(self):
        move = self._make_move()
        move.action_post()
        self.assertEqual(move.state, "posted")

    def test_required_partner_blocks(self):
        self.account_req.is_required_partner = True
        move = self._make_move()
        with self.assertRaisesRegex(ValidationError, "Partner required"):
            move.action_post()
        self.assertEqual(move.state, "draft")

    def test_required_partner_ok(self):
        self.account_req.is_required_partner = True
        move = self._make_move(partner=self.partner_a)
        move.action_post()
        self.assertEqual(move.state, "posted")

    def test_required_analytic_blocks(self):
        self.account_req.is_required_analytic = True
        move = self._make_move(partner=self.partner_a)
        with self.assertRaisesRegex(ValidationError, "Analytic distribution required"):
            move.action_post()

    def test_required_analytic_ok(self):
        self.account_req.is_required_analytic = True
        move = self._make_move(analytic=self.analytic)
        move.action_post()
        self.assertEqual(move.state, "posted")

    def test_both_required_lists_both_errors(self):
        self.account_req.write({"is_required_partner": True, "is_required_analytic": True})
        move = self._make_move()
        with self.assertRaisesRegex(ValidationError, "Partner required, Analytic distribution required"):
            move.action_post()

    def test_force_confirm_bypasses(self):
        self.account_req.write({"is_required_partner": True, "is_required_analytic": True})
        move = self._make_move(force=True)
        move.action_post()
        self.assertEqual(move.state, "posted")

    def test_partner_from_analytic(self):
        line = self.env["account.move.line"].new({
            "analytic_distribution": {str(self.analytic.id): 100},
        })
        self.assertEqual(line._get_partner_from_analytic_distribution(), self.partner_a)
