from django.contrib import admin
from django.utils.html import format_html

from .models import Categoria, Foto, Noticia

admin.site.site_header = "Tec Noticias"
admin.site.site_title = "Tec Noticias"
admin.site.index_title = "Administración"


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ["nombre", "slug"]
    search_fields = ["nombre"]
    prepopulated_fields = {"slug": ["nombre"]}


class FotoInline(admin.TabularInline):
    model = Foto
    extra = 0
    fields = ["vista", "imagen", "pie"]
    readonly_fields = ["vista"]

    @admin.display(description="Vista")
    def vista(self, foto):
        if foto.pk and foto.existe_archivo:
            return format_html('<img src="{}" style="max-height:60px">', foto.imagen.url)
        return "Sin archivo local"


@admin.register(Noticia)
class NoticiaAdmin(admin.ModelAdmin):
    list_display = ["id", "titulo", "fecha", "publicada", "categoria"]
    list_display_links = ["id", "titulo"]
    list_filter = ["publicada", "categoria", "fecha"]
    search_fields = ["titulo", "introduccion"]
    date_hierarchy = "fecha"
    list_per_page = 25
    inlines = [FotoInline]
    fieldsets = [
        (None, {"fields": ["titulo", "fecha", "categoria", "publicada", "introduccion", "contenido"]}),
        ("Datos de redacción", {"fields": ["edicion", "redaccion", "fotografia", "webmaster"]}),
        ("Información", {"fields": ["autor", "leida", "creada", "actualizada"], "classes": ["collapse"]}),
    ]
    readonly_fields = ["leida", "creada", "actualizada"]
