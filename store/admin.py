from django.contrib import admin, messages
from django.db.models import Count

from store.models import Collection, Product

# Register your models here.
@admin.register(Collection)
class CollectionAdmin(admin.ModelAdmin):
    list_display = ['title', 'products_count']
    search_fields = ['title']

    @admin.display(ordering='products_count')
    def products_count(self, collection):
        return collection.products_count

    def get_queryset(self, request):
        # add a field to queryset
        return super().get_queryset(request).annotate(
            products_count=Count('products')
        )

# example of django admin options
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    actions = ['clear_inventory']
    autocomplete_fields = ['collection']
    list_display = ['title', 'price', 'inventory_status']
    list_editable = ['price']
    ordering = ['price']
    list_per_page = 10
    # add a related field
    list_select_related = ['collection']
    # add searching capability
    search_fields = ['title__icontains']
    list_filter = ['collection', 'last_update']

    @admin.display(ordering='inventory')
    # adding computed field
    def inventory_status(self, product):
        if product.inventory < 10:
            return 'Low'
        else:
            return 'OK'

    # define custom action
    def clear_inventory(self, request, queryset):
        updated_count = queryset.update(inventory=0)
        self.message_user(
            request,
            f'{updated_count} products updated successfully',
            messages.SUCCESS
        )
