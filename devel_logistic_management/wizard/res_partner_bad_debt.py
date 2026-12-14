from odoo import fields, models, tools


class ResPartnerBadDebt(models.Model):
    _name = "res.partner.bad.debt"
    _description = "Customer Bad Debt Report"
    _auto = False
    _order = "bad_debt_date desc, partner_id"

    partner_id = fields.Many2one("res.partner", "Partner", readonly=True)
    agent_staff_id = fields.Many2one('res.partner', string="Agent Staff Name", readonly=True)
    date_due = fields.Date("Due Date", readonly=True)
    days_overdue = fields.Integer("Age", readonly=True)
    bad_debt_date = fields.Date("Bad Debt Date", readonly=True)
    shipment_id = fields.Many2one('operation.shipment', string='Shipment Ref#', readonly=True)
    invoice_ref = fields.Char("Our Invoice", readonly=True)
    total = fields.Float("Total", readonly=True)

    salesman = fields.Many2one("res.users", "Sales Rep", readonly=True)
    invoice_id = fields.Many2one("account.move", "Invoice", readonly=True)
    invoice_date = fields.Date("Invoice Date", readonly=True)

    def execute_bad_debt_query(self):
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute("""
            CREATE OR REPLACE VIEW %s AS (
                SELECT
                    ai.id AS id,
                    ai.id AS invoice_id,
                    ai.partner_id AS partner_id,
                    ai.agent_staff_id AS agent_staff_id,
                    ai.invoice_date_due AS date_due,
                    GREATEST(ai.bad_debt_date - ai.invoice_date_due, 0) AS days_overdue,
                    ai.bad_debt_date AS bad_debt_date,
                    ai.shipment_id AS shipment_id,
                    ai.name AS invoice_ref,
                    ai.amount_total_signed AS total,
                    ai.invoice_user_id AS salesman,
                    ai.invoice_date AS invoice_date
                FROM account_move ai
                WHERE ai.move_type = 'out_invoice'
                  AND ai.state = 'posted'
                  AND ai.bad_debt_date IS NOT NULL
            )
        """ % self._table)

    def init(self):
        self.execute_bad_debt_query()

    def open_document(self):
        action = self.env.ref("account.action_move_out_invoice_type").sudo().read()[0]
        action["views"] = [(self.env.ref("account.view_move_form").id, "form")]
        action["res_id"] = self.invoice_id.id
        return action