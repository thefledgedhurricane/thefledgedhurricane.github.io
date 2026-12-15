// Everything the portfolio says about Dr. Annaki lives here, in one place.
// Source: the previous site (thefledgedhurricane.github.io), rewritten in French.

export const person = {
  name: 'Ihababdelbasset Annaki',
  shortName: 'I. Annaki',
  title: 'Docteur en intelligence artificielle et réalité virtuelle',
  role: "Maître de conférences en intelligence artificielle et développement avancé, ESEF, Université Mohammed Premier, Oujda",
  pitch:
    "Je modélise la manière dont les humains se déplacent dans l'espace, à partir de données de réalité virtuelle, pour aider au diagnostic des troubles cognitifs et vestibulaires. J'enseigne l'algorithmique, la data science et l'IA aux futurs ingénieurs et enseignants.",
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
      "Apprentissage profond sur séries temporelles, clustering non supervisé et réalité virtuelle appliqués à l'analyse du comportement de navigation.",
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
  doi: string;
  citations: number;
  authors: string;
};

export const publications: Publication[] = [
  {
    year: 2025,
    title: 'Computational Analysis of Human Locomotor Patterns in Virtual Carpet Paradigm™ Using Ant Colony Algorithm',
    venue: 'Lecture Notes in Networks and Systems, vol. 1397',
    kind: 'Conférence',
    doi: '10.1007/978-3-031-90921-4_40',
    citations: 0,
    authors: 'Annaki I., Rahmoune M.',
  },
  {
    year: 2024,
    title: 'Overview of Data Augmentation Techniques in Time Series Analysis',
    venue: 'International Journal of Advanced Computer Science and Applications, vol. 15(1)',
    kind: 'Article',
    doi: '10.14569/IJACSA.2024.01501118',
    citations: 7,
    authors: 'Annaki I., Rahmoune M., Bourhaleb M.',
  },
  {
    year: 2023,
    title: 'Joint Unsupervised Deep Temporal Clustering for Modeling Human Behavior in Vestibular Dysfunction: A Study of Navigation Pattern',
    venue: 'Lecture Notes in Networks and Systems, vol. 669',
    kind: 'Conférence',
    doi: '10.1007/978-3-031-29860-8_96',
    citations: 0,
    authors: 'Annaki I., Rahmoune M., Bourhaleb M., Rahmoun N., Zaoui M., Castilla A., Berthoz A., Cohen B.',
  },
  {
    year: 2023,
    title: 'Spatiotemporal Clustering of Human Locomotion Neuropsychological Assessment in Virtual Reality Using Multi-step Model',
    venue: 'Lecture Notes in Networks and Systems, vol. 669',
    kind: 'Conférence',
    doi: '10.1007/978-3-031-29860-8_98',
    citations: 0,
    authors: 'Annaki I., Rahmoune M., Bourhaleb M., Zaoui M., Castilla A., Berthoz A., Cohen B.',
  },
  {
    year: 2023,
    title: 'Computational Analysis of Human Navigation Trajectories in the VR Magic Carpet™ Using K-Means',
    venue: 'Lecture Notes in Electrical Engineering, vol. 954',
    kind: 'Conférence',
    doi: '10.1007/978-981-19-6223-3_9',
    citations: 1,
    authors: 'Annaki I., Rahmoune M., Bourhaleb M.',
  },
  {
    year: 2023,
    title: 'Evaluating the Efficiency of Multilayer Perceptron Neural Network Architecture in Classifying Cognitive Impairments Related to Human Bipedal Spatial Navigation',
    venue: 'Lecture Notes in Networks and Systems, vol. 668',
    kind: 'Conférence',
    doi: '10.1007/978-3-031-29857-8_6',
    citations: 0,
    authors: 'Annaki I., Rahmoune M., Bourhaleb M., Zaoui M., Castilla A., Berthoz A., Cohen B.',
  },
  {
    year: 2023,
    title: 'Residual Neural Network Architecture for Identifying Vestibular Disease Based on Head Kinematic Characteristics (Velocity)',
    venue: 'Lecture Notes in Networks and Systems, vol. 669',
    kind: 'Conférence',
    doi: '10.1007/978-3-031-29860-8_94',
    citations: 0,
    authors: 'Annaki I., Rahmoune M., Bourhaleb M., Zaoui M., Castilla A., Berthoz A., Cohen B.',
  },
  {
    year: 2022,
    title: 'Clustering analysis of human navigation trajectories in a visuospatial memory locomotor task using K-Means and hierarchical agglomerative clustering',
    venue: 'E3S Web of Conferences, vol. 351',
    kind: 'Conférence',
    doi: '10.1051/e3sconf/202235101042',
    citations: 31,
    authors: 'Annaki I., Rahmoune M., Bourhaleb M., et al.',
  },
  {
    year: 2022,
    title: 'Computational Analysis of Human Navigation in a VR Spatial Memory Locomotor Assessment Using Density-Based Clustering Algorithm of Applications with Noise DBSCAN',
    venue: 'Lecture Notes in Networks and Systems, vol. 455',
    kind: 'Conférence',
    doi: '10.1007/978-3-031-02447-4_20',
    citations: 10,
    authors: 'Annaki I., Rahmoune M., Bourhaleb M., et al.',
  },
  {
    year: 2021,
    title: 'Computational Analysis of Human Navigation Trajectories in a Spatial Memory Locomotor Task',
    venue: 'Lecture Notes in Networks and Systems, vol. 211',
    kind: 'Conférence',
    doi: '10.1007/978-3-030-73882-2_22',
    citations: 9,
    authors: 'Annaki I., Rahmoune M., Bourhaleb M., et al.',
  },
];

export const totalCitations = publications.reduce((sum, p) => sum + p.citations, 0);

export type Talk = { date: string; title: string; place: string };

export const talks: Talk[] = [
  { date: 'Mai 2024', title: 'La réalité virtuelle en neuropsychologie, séminaire de recherche', place: 'Université Mohammed Premier, Oujda' },
  { date: 'Janv. 2023', title: 'ICDTA 2023, Digital Technologies and Applications', place: 'Fès' },
  { date: 'Avr. 2022', title: 'ICOA 2022, Optimization and Applications', place: 'Oujda' },
  { date: 'Janv. 2021', title: 'ICDTA 2021, Digital Technologies and Applications', place: 'Fès' },
];
