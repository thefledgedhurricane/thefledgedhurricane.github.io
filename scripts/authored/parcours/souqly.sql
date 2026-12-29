-- Base d’exemple de Souqly, chargée avant chaque exemple SQL des cours du parcours web.
CREATE TABLE artisans (
  id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  nom text NOT NULL,
  ville text NOT NULL,
  metier text NOT NULL,
  telephone text,
  inscrit_le date NOT NULL
);
CREATE TABLE categories (
  id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  nom text NOT NULL UNIQUE
);
CREATE TABLE produits (
  id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  nom text NOT NULL,
  prix numeric(10,2) NOT NULL CHECK (prix > 0),
  stock integer NOT NULL DEFAULT 0 CHECK (stock >= 0),
  artisan_id integer NOT NULL REFERENCES artisans(id),
  categorie_id integer REFERENCES categories(id)
);
CREATE TABLE clients (
  id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  nom text NOT NULL,
  email text NOT NULL UNIQUE,
  ville text NOT NULL
);
CREATE TABLE commandes (
  id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  client_id integer NOT NULL REFERENCES clients(id),
  passee_le date NOT NULL,
  statut text NOT NULL CHECK (statut IN ('en attente', 'payée', 'livrée', 'annulée'))
);
CREATE TABLE lignes_commande (
  commande_id integer NOT NULL REFERENCES commandes(id) ON DELETE CASCADE,
  produit_id integer NOT NULL REFERENCES produits(id),
  quantite integer NOT NULL CHECK (quantite > 0),
  prix_unitaire numeric(10,2) NOT NULL,
  PRIMARY KEY (commande_id, produit_id)
);
INSERT INTO artisans (nom, ville, metier, telephone, inscrit_le) VALUES
  ('Amina', 'Fès', 'potière', '0600000001', '2025-01-15'),
  ('Youssef', 'Marrakech', 'maroquinier', NULL, '2025-02-03'),
  ('Khadija', 'Taroudant', 'tisserande', '0600000003', '2025-02-20'),
  ('Brahim', 'Essaouira', 'ébéniste', '0600000004', '2025-04-11'),
  ('Salma', 'Fès', 'dinandière', NULL, '2025-06-30');
INSERT INTO categories (nom) VALUES ('Poterie'), ('Cuir'), ('Tapis'), ('Bois'), ('Bijoux');
INSERT INTO produits (nom, prix, stock, artisan_id, categorie_id) VALUES
  ('Tajine émaillé', 180, 12, 1, 1),
  ('Bol bleu de Fès', 60, 40, 1, 1),
  ('Sac en cuir', 450, 5, 2, 2),
  ('Babouches', 150, 0, 2, 2),
  ('Tapis berbère', 2400, 2, 3, 3),
  ('Coussin tissé', 220, 9, 3, 3),
  ('Boîte en thuya', 130, 15, 4, 4),
  ('Théière gravée', 320, 7, 1, NULL);
INSERT INTO clients (nom, email, ville) VALUES
  ('Nadia', 'nadia@example.com', 'Rabat'),
  ('Omar', 'omar@example.com', 'Oujda'),
  ('Lina', 'lina@example.com', 'Fès'),
  ('Hicham', 'hicham@example.com', 'Rabat');
INSERT INTO commandes (client_id, passee_le, statut) VALUES
  (1, '2025-09-02', 'livrée'), (2, '2025-09-10', 'livrée'), (1, '2025-10-05', 'payée'),
  (3, '2025-10-18', 'annulée'), (2, '2025-11-01', 'en attente');
INSERT INTO lignes_commande VALUES
  (1, 1, 2, 170), (1, 2, 4, 60), (2, 3, 1, 450), (3, 5, 1, 2400), (3, 7, 2, 130), (4, 2, 6, 60), (5, 6, 2, 220), (5, 1, 1, 180);
