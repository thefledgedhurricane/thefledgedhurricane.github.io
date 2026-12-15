// Everything the portfolio says about Dr. Annaki lives here, in one place.
// Source: the previous site (thefledgedhurricane.github.io), rewritten in French.

export const person = {
  name: 'Ihababdelbasset Annaki',
  shortName: 'I. Annaki',
  title: 'Docteur en intelligence artificielle et réalité virtuelle',
  role: "Maître de conférences en intelligence artificielle et développement avancé, ESEF, Université Mohammed Premier, Oujda",
  pitch:
    "Je développe des méthodes d'apprentissage de représentations pour les séries temporelles : un espace latent où, sans étiquettes, les données semblables se rassemblent et les motifs cachés apparaissent. Appliquées notamment à la navigation humaine en réalité virtuelle.",
  location: 'Oujda, Maroc',
  github: 'https://github.com/thefledgedhurricane',
};

export type Role = {
  org: string;
  position: string;
  period: string;
  place: string;
  summary: string;
  current?: boolean;
};

export const experience: Role[] = [
  {
    org: 'Université Mohammed Premier, ESEF',
    position: 'Maître de conférences en IA et développement avancé',
    period: 'Depuis sept. 2024',
    place: 'Oujda',
    summary:
      "Enseignement et recherche en intelligence artificielle et en développement logiciel, avec un accent sur les technologies éducatives.",
    current: true,
  },
  {
    org: 'Laboratoire LARSA',
    position: 'Chercheur en IA et réalité virtuelle',
    period: 'Depuis janv. 2020',
    place: 'Oujda',
    summary:
      "Apprentissage de représentations et clustering non supervisé sur séries temporelles, appliqués à l'analyse du comportement de navigation en réalité virtuelle.",
    current: true,
  },
  {
    org: 'Kaggle',
    position: 'Mentor, programme KaggleX BIPOC',
    period: 'Août – nov. 2023',
    place: 'À distance',
    summary: 'Accompagnement de futurs data scientists : méthode, projets, transformation numérique.',
  },
  {
    org: 'Kertys',
    position: 'Consultant en Business Intelligence',
    period: 'Oct. 2017 – nov. 2019',
    place: 'Casablanca',
    summary:
      'Planification, gestion de contenu d’entreprise et BI ; développement full-stack et visualisation de données.',
  },
];

export type Degree = {
  school: string;
  degree: string;
  period: string;
  note?: string;
};

export const education: Degree[] = [
  {
    school: 'Université Mohammed Premier',
    degree: 'Doctorat en intelligence artificielle et réalité virtuelle',
    period: '2020 – 2024',
    note: 'Mention très honorable',
  },
  {
    school: 'The Wharton School',
    degree: 'Spécialisation en entrepreneuriat',
    period: '2021',
  },
  {
    school: 'INSEA, Rabat',
    degree: "Diplôme d'ingénieur d'État, Data Engineering et BI",
    period: '2014 – 2017',
  },
  {
    school: 'Classes préparatoires',
    degree: 'Mathématiques et physique',
    period: '2012 – 2014',
  },
];

export type Publication = {
  year: number;
  title: string;
  venue: string;
  kind: 'Article' | 'Conférence';
  /** Missing for papers whose DOI is not known yet: they link to a Google Scholar search instead. */
  doi?: string;
  citations: number;
  authors: string;
  topic: Topic;
};

/** Research themes, in their fixed colour order (validated for colour-blind separation). */
export const topics = [
  { id: 'clustering', label: 'Clustering et analyse de trajectoires', color: '#2F5BEA' },
  { id: 'deep', label: 'Apprentissage profond sur séries temporelles', color: '#0F8F7E' },
  { id: 'rl', label: 'Apprentissage par renforcement', color: '#C98A12' },
  { id: 'business', label: 'IA appliquée à l’entreprise', color: '#C2416B' },
] as const;
export type Topic = (typeof topics)[number]['id'];

export const publications: Publication[] = [
  {
    year: 2026,
    title: 'Synergizing HR Analytics and Employer Branding: A Conceptual AI Framework for Sustainable Engineering Competitiveness',
    venue: 'International Conference on Artificial Intelligence for Sustainable…, 2026',
    kind: 'Conférence',
    citations: 0,
    authors: 'Annaki I., Moussafir K.',
    topic: 'business',
  },
  {
    year: 2025,
    title: 'Choosing the Arena: A Systematic Review of Simulators for Deep Reinforcement Learning in Mobile Robot Navigation',
    venue: 'International Journal of Advanced Computer Science and Applications, vol. 16(12)',
    kind: 'Article',
    citations: 2,
    authors: 'Haja Z., Kelmoua L., Annaki I., Berrich J., Bouchentouf T.',
    topic: 'rl',
  },
  {
    year: 2025,
    title: 'AI-Driven Marketing Co-Creation in Esports: A Digital Economy Perspective',
    venue: 'International Conference on Digital Technologies and Applications (ICDTA)',
    kind: 'Conférence',
    citations: 0,
    authors: 'Moussafir K., Annaki I.',
    topic: 'business',
  },
  {
    year: 2024,
    title: 'Computational Analysis of Human Locomotor Patterns in Virtual Carpet Paradigm™ Using Ant Colony Algorithm',
    venue: 'Lecture Notes in Networks and Systems, vol. 1397',
    kind: 'Conférence',
    doi: '10.1007/978-3-031-90921-4_40',
    citations: 0,
    authors: 'Annaki I., Rahmoune M.',
    topic: 'clustering',
  },
  {
    year: 2024,
    title: 'Overview of Data Augmentation Techniques in Time Series Analysis',
    venue: 'International Journal of Advanced Computer Science and Applications, vol. 15(1)',
    kind: 'Article',
    doi: '10.14569/IJACSA.2024.01501118',
    citations: 32,
    authors: 'Annaki I., Rahmoune M., Bourhaleb M.',
    topic: 'deep',
  },
  {
    year: 2023,
    title: 'Joint Unsupervised Deep Temporal Clustering for Modeling Human Behavior in Vestibular Dysfunction: A Study of Navigation Pattern',
    venue: 'Lecture Notes in Networks and Systems, vol. 669',
    kind: 'Conférence',
    doi: '10.1007/978-3-031-29860-8_96',
    citations: 0,
    authors: 'Annaki I., Rahmoune M., Bourhaleb M., Rahmoun N., Zaoui M., Castilla A., Berthoz A., Cohen B.',
    topic: 'clustering',
  },
  {
    year: 2023,
    title: 'Spatiotemporal Clustering of Human Locomotion Neuropsychological Assessment in Virtual Reality Using Multi-step Model',
    venue: 'Lecture Notes in Networks and Systems, vol. 669',
    kind: 'Conférence',
    doi: '10.1007/978-3-031-29860-8_98',
    citations: 0,
    authors: 'Annaki I., Rahmoune M., Bourhaleb M., Zaoui M., Castilla A., Berthoz A., Cohen B.',
    topic: 'clustering',
  },
  {
    year: 2022,
    title: 'Computational Analysis of Human Navigation Trajectories in the VR Magic Carpet™ Using K-Means',
    venue: 'Lecture Notes in Electrical Engineering, vol. 954',
    kind: 'Conférence',
    doi: '10.1007/978-981-19-6223-3_9',
    citations: 2,
    authors: 'Annaki I., Rahmoune M., Bourhaleb M.',
    topic: 'clustering',
  },
  {
    year: 2023,
    title: 'Evaluating the Efficiency of Multilayer Perceptron Neural Network Architecture in Classifying Cognitive Impairments Related to Human Bipedal Spatial Navigation',
    venue: 'Lecture Notes in Networks and Systems, vol. 668',
    kind: 'Conférence',
    doi: '10.1007/978-3-031-29857-8_6',
    citations: 2,
    authors: 'Annaki I., Rahmoune M., Bourhaleb M., Zaoui M., Castilla A., Berthoz A., Cohen B.',
    topic: 'deep',
  },
  {
    year: 2023,
    title: 'Residual Neural Network Architecture for Identifying Vestibular Disease Based on Head Kinematic Characteristics (Velocity)',
    venue: 'Lecture Notes in Networks and Systems, vol. 669',
    kind: 'Conférence',
    doi: '10.1007/978-3-031-29860-8_94',
    citations: 0,
    authors: 'Annaki I., Rahmoune M., Bourhaleb M., Zaoui M., Castilla A., Berthoz A., Cohen B.',
    topic: 'deep',
  },
  {
    year: 2022,
    title: 'Clustering analysis of human navigation trajectories in a visuospatial memory locomotor task using K-Means and hierarchical agglomerative clustering',
    venue: 'E3S Web of Conferences, vol. 351',
    kind: 'Conférence',
    doi: '10.1051/e3sconf/202235101042',
    citations: 8,
    authors: 'Annaki I., Rahmoune M., Bourhaleb M., et al.',
    topic: 'clustering',
  },
  {
    year: 2022,
    title: 'Computational Analysis of Human Navigation in a VR Spatial Memory Locomotor Assessment Using Density-Based Clustering Algorithm of Applications with Noise DBSCAN',
    venue: 'Lecture Notes in Networks and Systems, vol. 455',
    kind: 'Conférence',
    doi: '10.1007/978-3-031-02447-4_20',
    citations: 9,
    authors: 'Annaki I., Rahmoune M., Bourhaleb M., et al.',
    topic: 'clustering',
  },
  {
    year: 2021,
    title: 'Computational Analysis of Human Navigation Trajectories in a Spatial Memory Locomotor Task',
    venue: 'Lecture Notes in Networks and Systems, vol. 211',
    kind: 'Conférence',
    doi: '10.1007/978-3-030-73882-2_22',
    citations: 10,
    authors: 'Annaki I., Rahmoune M., Bourhaleb M., et al.',
    topic: 'clustering',
  },
];

// Sorted newest first; citation counts and h-index from Google Scholar (Dec. 2026).
publications.sort((a, b) => b.year - a.year);

export const totalCitations = publications.reduce((sum, p) => sum + p.citations, 0);
export const hIndex = 4;

export const publicationUrl = (p: Publication) =>
  p.doi ? `https://doi.org/${p.doi}` : `https://scholar.google.com/scholar?q=${encodeURIComponent(`"${p.title}"`)}`;
