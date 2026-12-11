from django.db import migrations


def fill_product_details(apps, schema_editor):
    Product = apps.get_model('shop', 'Product')
    products = Product.objects.using(schema_editor.connection.alias).filter(
        slug='ruby-crush', shade='', finish='', application='',
    )
    products.filter(
        description='Long-lasting nail polish for a glossy manicure. Apply thin coats and finish with a top coat.',
    ).update(description='A rich ruby-red nail polish for a classic manicure, with a glossy finish on short or long nails.')
    products.update(
        shade='Ruby red',
        finish='Glossy',
        application='Start with clean, dry nails. Apply a base coat and two thin coats of polish, '
                    'letting each coat dry. Finish with a top coat.',
    )


class Migration(migrations.Migration):
    dependencies = [('shop', '0004_cart_stock_and_order_status')]

    operations = [migrations.RunPython(fill_product_details, migrations.RunPython.noop)]
