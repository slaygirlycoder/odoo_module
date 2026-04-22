# -*- coding: utf-8 -*-
{
    'name': "AlMiyah Djazair - Gestion Réclamations",
    
    'summary': """Gestion des réclamations commerciales""",
    
    'description': """
        Module de gestion des réclamations pour AlMiyah Djazair:
        - Saisie des réclamations en ligne et au guichet
        - Gestion des réclamants (citoyens et entreprises)
        - Suivi et traitement des réclamations commerciales
        - Génération d'accusés de réception
    """,
    
    'author': "ESI - Projet PGI",
    'website': "http://www.almiyah-djazair.dz",
    
    'category': 'Services',
    'version': '1.0',
    
    'depends': [
        'base',
        'crm',
        'website',
        'hr',
        'account',
        'contacts',
    ],
    
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'data/sequences.xml',
        'views/reclamant_views.xml',
        'views/reclamation_views.xml',
        'views/pv_commission_views.xml',  # ← AJOUTEZ
        'views/menus.xml',
        'views/website_reclamation_form.xml',
        'reports/accuse_reception_report.xml',
        'reports/pv_commission_report.xml',  # ← AJOUTEZ
    ],
    
    'demo': [],
    
    'installable': True,
    'application': True,
    'auto_install': False,
}