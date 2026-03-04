from odoo import http, fields
from odoo.http import request
import base64
from odoo.addons.website.controllers.main import Website

class CustomWebsiteController(Website):
    @http.route('/', type='http', auth="public", website=True, sitemap=False)
    def index(self, **kw):
        if request.env.user.has_group('base.group_user'):
            return super(CustomWebsiteController, self).index(**kw)
        return request.redirect('/web')

class SupplierFormController(http.Controller):

    @http.route('/supplier/form/<string:token>', type='http', auth="public", website=True)
    def supplier_form(self, token, **kwargs):
        partner = request.env['res.partner'].sudo().search([('supplier_token', '=', token)], limit=1)
        if not partner:
            return request.render('supplier_registration.supplier_error_template', {})
            
        banks = request.env['res.bank'].sudo().search([])
        countries = request.env['res.country'].sudo().search([])
        states = request.env['res.country.state'].sudo().search([])
        
        return request.render('supplier_registration.supplier_form_template', {
            'partner': partner,
            'banks': banks,
            'countries': countries,
            'states': states,
        })

    @http.route('/supplier/form/submit', type='http', auth="public", methods=['POST'], website=True)
    def supplier_form_submit(self, **post):
        partner_id = int(post.get('partner_id', 0))
        partner = request.env['res.partner'].sudo().browse(partner_id)
        
        if partner.exists():
            cp1_name = post.get('cp1_name')
            cp1_email = post.get('cp1_email')
            cp1_phone = post.get('cp1_phone')
            cp2_name = post.get('cp2_name')
            cp2_email = post.get('cp2_email')
            cp2_phone = post.get('cp2_phone')

            update_vals = {}
            if post.get('name'): update_vals['name'] = post.get('name')
            if post.get('street'):
                update_vals['street'] = post.get('street')

            if post.get('city'):
                update_vals['city'] = post.get('city')

            if post.get('zip'):
                update_vals['zip'] = post.get('zip')

            state_id = post.get('state_id')
            if state_id and state_id.isdigit():
                update_vals['state_id'] = int(state_id)

            if post.get('country_id'):
                update_vals['country_id'] = int(post.get('country_id'))

            if post.get('email'):
                update_vals['email'] = post.get('email')

            if post.get('phone'):
                update_vals['phone'] = post.get('phone')
            if post.get('website'): update_vals['website'] = post.get('website')
                
            update_vals.update({
                'tripper_account_status': post.get('tripper_account_status'),
                'tripper_remittance_pref': post.get('tripper_remittance_pref'),
                'tripper_remittance_fax': post.get('tripper_remittance_fax'),
                'tripper_remittance_email': post.get('tripper_remittance_email'),
                'tripper_auth_name': post.get('tripper_auth_name'),
                'tripper_auth_date': post.get('tripper_auth_date'),
            })

            partner.sudo().write(update_vals)
            
            for cp_name, cp_email, cp_phone in [(cp1_name, cp1_email, cp1_phone), (cp2_name, cp2_email, cp2_phone)]:
                if cp_name:
                    cp = request.env['res.partner'].sudo().search([('parent_id', '=', partner.id), ('email', '=', cp_email)], limit=1)
                    if cp:
                        cp.sudo().write({'email': cp_email, 'phone': cp_phone, 'type': 'contact', 'function': False})
                    else:
                        request.env['res.partner'].sudo().create({'name': cp_name, 'email': cp_email, 'phone': cp_phone, 'parent_id': partner.id, 'type': 'contact'})

            acc_number = post.get('tripper_beneficiary_account')
            bank_id_input = post.get('bank_id') 
            
            if acc_number:
                bank_vals = {
                    'acc_number': acc_number,
                    'partner_id': partner.id,
                    'acc_holder_name': post.get('tripper_beneficiary_name') or partner.name,
                    'tripper_bank_account_type': post.get('tripper_bank_account_type'),
                    'tripper_bank_account_other': post.get('tripper_bank_account_other'),
                    'tripper_swift': post.get('tripper_swift'),
                }
                
                # --- LOGIKA TANGKAP DATA BANK LENGKAP DARI MODAL ---
                if bank_id_input == 'other_new':
                    new_bank_name = post.get('new_bank_name')
                    if new_bank_name:
                        new_bank_vals = {
                            'name': new_bank_name,
                            'bic': post.get('new_bank_bic'),
                            'street': post.get('new_bank_street'),
                            'street2': post.get('new_bank_street2'),
                            'city': post.get('new_bank_city'),
                            'zip': post.get('new_bank_zip'),
                            'phone': post.get('new_bank_phone'),
                            'email': post.get('new_bank_email'),
                        }
                        if post.get('new_bank_state_id'):
                            new_bank_vals['state'] = int(post.get('new_bank_state_id'))
                        if post.get('new_bank_country_id'):
                            new_bank_vals['country'] = int(post.get('new_bank_country_id'))
                            
                        # Buat master bank baru di Odoo
                        new_bank = request.env['res.bank'].sudo().create(new_bank_vals)
                        bank_vals['bank_id'] = new_bank.id
                elif bank_id_input:
                    bank_vals['bank_id'] = int(bank_id_input)
                    
                if 'tripper_bank_document' in request.httprequest.files:
                    file = request.httprequest.files.get('tripper_bank_document')
                    if file and file.filename:
                        bank_vals['tripper_bank_document'] = base64.b64encode(file.read())
                        bank_vals['tripper_bank_document_name'] = file.filename

                existing_bank = request.env['res.partner.bank'].sudo().search([('partner_id', '=', partner.id),('acc_number', '=', acc_number)], limit=1)
                
                if existing_bank:
                    existing_bank.sudo().write(bank_vals)
                else:
                    request.env['res.partner.bank'].sudo().create(bank_vals)
            
            return request.render('supplier_registration.supplier_thanks_template', {})
        
        return request.render('supplier_registration.supplier_error_template', {})