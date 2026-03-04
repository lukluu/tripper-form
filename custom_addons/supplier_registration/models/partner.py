from odoo import models, fields, api
import uuid

class ResPartner(models.Model):
    _inherit = 'res.partner'

    supplier_token = fields.Char(string='Form Token', readonly=True, copy=False)
    supplier_form_url = fields.Char(string='Form URL', compute='_compute_supplier_form_url')

    tripper_account_status = fields.Selection([('new', 'Set up new account'), ('change', 'Change account profile')], string="Account Status")
    tripper_contact_person_1 = fields.Char(string="Contact Person 1 Email/Phone")
    tripper_contact_person_2 = fields.Char(string="Contact Person 2 Email/Phone")
    tripper_remittance_pref = fields.Selection([('fax', 'Fax'), ('email', 'Email')], string="Remittance Advice Preference")
    tripper_remittance_fax = fields.Char(string="Remittance Fax No")
    tripper_remittance_email = fields.Char(string="Remittance Email")

    tripper_bank_account_type = fields.Selection([('checking', 'Checking'), ('saving', 'Saving'), ('other', 'Other')], string="Account Type")
    tripper_bank_account_other = fields.Char(string="Other Account Type")
    tripper_bank_name = fields.Char(string="Bank Name")
    tripper_bank_address = fields.Text(string="Bank Address")
    tripper_beneficiary_name = fields.Char(string="Beneficiary Name")
    tripper_beneficiary_account = fields.Char(string="Beneficiary Account #")
    tripper_swift = fields.Char(string="SWIFT#")
    tripper_bank_document = fields.Binary(string="Bank Document", attachment=True)
    tripper_bank_document_name = fields.Char(string="Bank Document Name")
    
    tripper_auth_name = fields.Char(string="Authorized Name")
    tripper_auth_date = fields.Date(string="Authorized Date")

    tripper_verified_by = fields.Char(string="Verified by")
    tripper_verified_date = fields.Date(string="Verified Date")
    tripper_vendor_id = fields.Char(string="Tripper vendor ID")

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('supplier_token'):
                vals['supplier_token'] = uuid.uuid4().hex[:15]
        return super(ResPartner, self).create(vals_list)

    def _compute_supplier_form_url(self):
        for record in self:
            if record.supplier_token:
                base_url = self.env['ir.config_parameter'].sudo().get_param('web.base.url')
                record.supplier_form_url = f"{base_url}/supplier/form/{record.supplier_token}"
            else:
                record.supplier_form_url = False
                
class ResPartnerBank(models.Model):
    _inherit = 'res.partner.bank'

    tripper_bank_account_type = fields.Selection([('checking', 'Checking'), ('saving', 'Saving'), ('other', 'Other')], string="Account Type")
    tripper_bank_account_other = fields.Char(string="Other Account Type")
    tripper_swift = fields.Char(string="SWIFT#")
    tripper_bank_document = fields.Binary(string="Bank Document", attachment=True)
    tripper_bank_document_name = fields.Char(string="Bank Document Name")

    def action_view_document(self):
        self.ensure_one()
        if self.tripper_bank_document:
            url = f"/web/content/res.partner.bank/{self.id}/tripper_bank_document/{self.tripper_bank_document_name or 'document'}"
            return {
                'type': 'ir.actions.act_url',
                'url': url,
                'target': 'new', 
            }