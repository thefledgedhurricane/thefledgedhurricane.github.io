"""Schéma Souqly pour les exemples Supabase."""
SCHEMA = """
create table produits (id bigint generated always as identity primary key, nom text not null, prix numeric(10,2) not null check (prix > 0), stock int not null default 0 check (stock >= 0), artisan_id bigint);
create table artisans (id bigint generated always as identity primary key, nom text not null, ville text not null);
alter table produits add foreign key (artisan_id) references artisans(id);
insert into artisans (nom, ville) values ('Amina', 'Fès'), ('Driss', 'Safi'), ('Hassan', 'Marrakech');
insert into produits (nom, prix, stock, artisan_id) values ('Tapis berbère', 1200, 3, 1), ('Vase bleu', 90, 12, 2), ('Bol zellige', 35, 40, 2), ('Lampe en cuivre', 450, 5, 3), ('Plateau gravé', 280, 0, 3);
"""
OUVERT = SCHEMA + """
alter table produits enable row level security; alter table artisans enable row level security;
create policy "lecture" on produits for select using (true); create policy "lecture" on artisans for select using (true);
"""
COMMANDES = """
create table commandes (id bigint generated always as identity primary key, client_id uuid not null default auth.uid() references auth.users(id) on delete cascade, article text not null, total numeric(10,2) not null);
alter table commandes enable row level security;
"""
SARA = "11111111-1111-1111-1111-111111111111"
YOUSSEF = "22222222-2222-2222-2222-222222222222"
UTILISATEURS = f"insert into auth.users (id, aud, role, email) values ('{SARA}', 'authenticated', 'authenticated', 'sara@example.com'), ('{YOUSSEF}', 'authenticated', 'authenticated', 'youssef@example.com');\n"


def en_tant_que(role, uid=None):
    c = '{"role":"%s"%s}' % (role, f',"sub":"{uid}"' if uid else "")
    return f"set local role {role}; set local request.jwt.claims = '{c}';"
