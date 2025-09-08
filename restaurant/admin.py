from django.contrib import admin
from .models import  Produit, Reservation,ProduitCommande,Commande,Contact
admin.site.register(Produit)
admin.site.register(Reservation)
admin.site.register(Commande)
# admin.site.register(ProduitCommande)
admin.site.register(Contact)