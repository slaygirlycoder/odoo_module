# controllers/main.py
# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request
import base64

class ReclamationController(http.Controller):
    
    @http.route('/reclamation/formulaire', type='http', auth='public', website=True)
    def reclamation_form(self, **kwargs):
        """Afficher le formulaire de réclamation"""
        return request.render('almiyah_reclamations.reclamation_form_page')
    
    @http.route('/reclamation/submit', type='http', auth='public', website=True, methods=['POST'], csrf=True)
    def reclamation_submit(self, **post):
        """Soumettre une réclamation"""
        # Créer ou récupérer le partenaire (réclamant)
        partner_vals = {
            'name': post.get('name'),
            'street': post.get('street'),
            'commune': post.get('commune'),
            'phone': post.get('phone'),
            'email': post.get('email'),
            'type_reclamant': post.get('type_reclamant'),
        }
        
        # Rechercher si le partenaire existe déjà
        partner = request.env['res.partner'].sudo().search([
            ('phone', '=', post.get('phone'))
        ], limit=1)
        
        if not partner:
            partner = request.env['res.partner'].sudo().create(partner_vals)
        
        # Créer la réclamation
        reclamation_vals = {
            'is_reclamation': True,
            'partner_id': partner.id,
            'name': post.get('objet_reclamation'),
            'objet_reclamation': post.get('objet_reclamation'),
            'description': post.get('description'),
            'type_reclamation': 'commercial',
            'canal_saisie': 'en_ligne',
            'type': 'opportunity',
        }
        
        reclamation = request.env['crm.lead'].sudo().create(reclamation_vals)
        
        # Gérer les pièces jointes
        attachments = request.httprequest.files.getlist('attachments')
        for attachment in attachments:
            if attachment:
                attachment_vals = {
                    'name': attachment.filename,
                    'datas': base64.b64encode(attachment.read()),
                    'res_model': 'crm.lead',
                    'res_id': reclamation.id,
                }
                request.env['ir.attachment'].sudo().create(attachment_vals)
        
        # Rediriger vers la page de confirmation
        return request.render('almiyah_reclamations.reclamation_confirmation_page', {
            'numero_reclamation': reclamation.numero_reclamation
        })
    
    @http.route('/reclamation/suivi', type='http', auth='public', website=True)
    def reclamation_suivi(self, **kwargs):
        """Page de suivi de réclamation"""
        return request.render('almiyah_reclamations.reclamation_suivi_page')
    
    @http.route('/reclamation/suivi/search', type='http', auth='public', website=True)
    def reclamation_suivi_search(self, numero=None, **kwargs):
        """Rechercher une réclamation par numéro"""
        reclamation = None
        if numero:
            reclamation = request.env['crm.lead'].sudo().search([
                ('numero_reclamation', '=', numero),
                ('is_reclamation', '=', True)
            ], limit=1)
        
        return request.render('almiyah_reclamations.reclamation_suivi_page', {
            'reclamation': reclamation
        })
 # MALAAAAAK 
    @http.route('/reclamation/suivi/search', type='http', auth='public', website=True)
    def reclamation_suivi_search(self, numero=None, **kwargs):
        reclamation = None
        if numero:
            reclamation = request.env['crm.lead'].sudo().search([
                ('numero_reclamation', '=', numero),
                ('is_reclamation', '=', True)
            ], limit=1)
    
        return request.render('almiyah_reclamations.reclamation_suivi_page', {
            'reclamation': reclamation,
            'historique': reclamation.message_ids if reclamation else []
        })
 
       
    