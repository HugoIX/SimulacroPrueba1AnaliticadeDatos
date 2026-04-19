import matplotlib.pyplot as plt
import matplotlib.patches as patches

fig, ax = plt.subplots(figsize=(10, 8))
ax.axis('off')

def draw_box(ax, x, y, width, height, title, fields, color):
    # Box
    rect = patches.Rectangle((x, y), width, height, linewidth=1.5, edgecolor='black', facecolor=color, zorder=2)
    ax.add_patch(rect)
    # Title
    ax.text(x + width/2, y + height - 0.3, title, weight='bold', horizontalalignment='center', fontsize=11, zorder=3)
    ax.plot([x, x+width], [y+height-0.5, y+height-0.5], color='black', linewidth=1)
    # Fields
    for i, field in enumerate(fields):
        ax.text(x + 0.1, y + height - 0.8 - (i*0.3), field, fontsize=9, zorder=3)

# Coordinates
fact_x, fact_y = 3.5, 3.0
box_w, box_h = 2.8, 3.5

# Fact Table
fact_fields = ['venta_id (PK)', 'order_id', 'producto_id (FK)', 'cliente_id (FK)', 'envio_id (FK)', 'tiempo_id (FK)', 'amount (num)', 'qty (int)', 'ticket_promedio', 'status', 'currency']
draw_box(ax, fact_x, fact_y, box_w, 4.0, 'fact_ventas', fact_fields, '#e1f5fe')

# Demensions
dim_w, dim_h = 2.2, 2.0
draw_box(ax, 0.5, 6.0, dim_w, dim_h, 'dim_producto', ['producto_id (PK)', 'sku', 'style', 'category', 'size'], '#fff8e1')
draw_box(ax, 7.1, 6.0, dim_w, dim_h, 'dim_cliente', ['cliente_id (PK)', 'b2b', 'fulfilled_by', 'fulfilment', 'sales_channel'], '#fff8e1')
draw_box(ax, 0.5, 1.0, dim_w, dim_h+.3, 'dim_tiempo', ['tiempo_id (PK)', 'fecha', 'dia/mes/trimestre', 'anio', 'semana_del_anio', 'nombre_mes/dia'], '#fff8e1')
draw_box(ax, 7.1, 1.0, dim_w, dim_h+.3, 'dim_envio', ['envio_id (PK)', 'ship_service_level', 'ship_city', 'ship_state', 'ship_country', 'ship_postal_code'], '#fff8e1')

# Lines (Connections)
# dim_producto to fact
ax.plot([2.7, fact_x], [7.0, 6.0], 'k-', lw=1.5, zorder=1)
# dim_cliente to fact
ax.plot([7.1, fact_x+box_w], [7.0, 6.0], 'k-', lw=1.5, zorder=1)
# dim_tiempo to fact
ax.plot([2.7, fact_x], [2.1, 4.0], 'k-', lw=1.5, zorder=1)
# dim_envio to fact
ax.plot([7.1, fact_x+box_w], [2.1, 4.0], 'k-', lw=1.5, zorder=1)

plt.title('RetailCo Data Warehouse - Esquema Estrella', fontsize=14, weight='bold', pad=20)
plt.savefig('star_schema.png', dpi=300, bbox_inches='tight')
print("Imagen generada correctamente: star_schema.png")
