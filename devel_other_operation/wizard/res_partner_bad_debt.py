from odoo import fields, models, tools


class InheritResPartnerBadDebt(models.Model):
    _inherit = "res.partner.bad.debt"

    other_service_id = fields.Many2one('other.operation', string='Other Service Ref.', readonly=True)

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
                    ai.other_service_id AS other_service_id,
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