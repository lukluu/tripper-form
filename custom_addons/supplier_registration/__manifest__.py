{
    'name': 'Supplier Registration Website',
    'version': '3.1',
    'summary': 'Public Supplier Registration Form',
    'category': 'Website',
    'depends': ['base', 'contacts', 'website', 'calendar'],
    'data': [
        'views/menu_view.xml',
        'views/website_template.xml',
        'views/partner_view.xml'
    ],
    'installable': True,
    'application': True,
}