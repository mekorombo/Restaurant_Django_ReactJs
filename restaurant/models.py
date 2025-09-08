
from django.contrib.auth.models import BaseUserManager, AbstractBaseUser
from django.db import models
import os
from django.conf import settings

from PIL import Image
class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None):
        if not email:
            raise ValueError("The Email field must be set")
        email = self.normalize_email(email)
        user = self.model(email=email)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None):
        user = self.create_user(email, password=password)
        user.is_admin = True
        user.save(using=self._db)
        return user

class CustomUser(AbstractBaseUser):
    nom = models.CharField(max_length=255, null=True)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=128)
    
    USERNAME_FIELD = 'email'  # Indique le champ à utiliser comme nom d'utilisateur
    REQUIRED_FIELDS = []  # Les champs supplémentaires nécessaires lors de la création d'un superutilisateur

    objects = CustomUserManager()

    def has_perm(self, perm, obj=None):
        return True

    def has_module_perms(self, app_label):
        return True

    @property
    def is_staff(self):
        return self.is_admin

    @property
    def is_superuser(self):
        return self.is_admin
    
    def __str__(self):
        return f"CustomUser(nom={self.nom}, email={self.email}, is_admin={self.is_admin})"

def upload_to(instance, filename):
    base_filename = os.path.basename(filename)
    destination_path_1 = os.path.join('', base_filename)
   
    return destination_path_1



class Produit(models.Model):
    nom = models.CharField(max_length=255)
    description = models.TextField()
    prix_old = models.DecimalField(max_digits=10, decimal_places=2)
    prix_new = models.DecimalField(max_digits=10, decimal_places=2)
    categorie = models.CharField(max_length=100)
    photo = models.ImageField(upload_to=upload_to, null=True, blank=True)
    
    def __str__(self):
        image_path = os.path.join(settings.MEDIA_ROOT, str(self.photo))
        
        return f"{self.nom} - Numéro : {self.id}"
    

class Reservation(models.Model):
    nom_restaurant = models.CharField(max_length=255)
    nombre_personne = models.PositiveIntegerField()
    date = models.DateField()
    time = models.TimeField()
    email = models.EmailField(unique=False,null=True, blank=True)

    def __str__(self):
        return f"Reservation numèro :  {self.id}  La date {self.date}"
    
class Commande(models.Model):
    total = models.DecimalField(max_digits=10, decimal_places=2)
    email = models.EmailField()
    nom_client = models.CharField(max_length=255, null=False, blank=True)
    statut = models.CharField(max_length=255, default='en cours')
    nom_commande = models.CharField(max_length=255, null=True, blank=True)
    adresse = models.CharField(max_length=255, null=True, blank=True)


    def __str__(self):
        return f"Commande(total={self.total}, email={self.email}, nom_client={self.nom_client}, statut={self.statut}, nom_commande={self.nom_commande})"
    
class ProduitCommande(models.Model):
    commande = models.ForeignKey(Commande, on_delete=models.CASCADE, related_name='produit_commandes')
    produit_code = models.CharField(max_length=255)
    produit_nom = models.CharField(max_length=255)
    quantite = models.IntegerField()
    prix_unitaire = models.DecimalField(max_digits=10, decimal_places=2)
    total = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"ProduitCommande(commande={self.commande.id}, produit_code={self.produit_code}, produit_nom={self.produit_nom}, quantite={self.quantite}, prix_unitaire={self.prix_unitaire}, total={self.total})"

class Contact(models.Model):
    nom = models.CharField(max_length=100)
    email = models.EmailField()
    sujet = models.CharField(max_length=200)
    message = models.TextField()
    reponse = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Message de {self.nom} - {self.sujet}"