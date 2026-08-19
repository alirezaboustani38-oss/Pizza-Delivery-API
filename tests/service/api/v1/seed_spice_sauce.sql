
INSERT INTO spice (id, name, price, stock)
VALUES ('22222222-2222-2222-2222-222222222222', 'Default Spice', 0.00, 60)
ON CONFLICT (id) DO NOTHING;


INSERT INTO sauce (id, name, price, description, stock, spice_id)
VALUES (
    '11111111-1111-1111-1111-111111111111', 
    'Default Tomato Sauce', 
    0.00, 
    'Automatically assigned default sauce', 
    1, 
    '22222222-2222-2222-2222-222222222222'
)
ON CONFLICT (id) DO NOTHING;