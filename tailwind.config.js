/** @type {import('tailwindcss').Config} */

// Institutional palette: white page, graphite text, one deep navy.
const navy = {
  50: '#EEF2F7',
  100: '#D9E1EC',
  200: '#B3C3D9',
  300: '#8199BC',
  400: '#4F6E9C',
  500: '#2C4D7C',
  600: '#1C3A66',
  700: '#132E55',
  800: '#0E2547',
  900: '#0B1E3B',
  950: '#07142A',
};
const steel = {
  50: '#F2F5F8',
  100: '#E3E9EF',
  200: '#C6D2DE',
  300: '#9DB1C6',
  400: '#7591AE',
  500: '#56769A',
  600: '#435E7E',
  700: '#364B64',
  800: '#2A3A4D',
  900: '#1D2836',
};
const ink = {
  DEFAULT: '#15171B',
  50: '#F7F7F6',
  100: '#EFEFED',
  200: '#E3E4E6',
  300: '#CFD1D5',
  400: '#A3A7AE',
  500: '#7A7F88',
  600: '#5D626B',
  700: '#41454C',
  800: '#272A30',
  900: '#15171B',
  950: '#0C0D10',
};

module.exports = {
  content: ['./src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        navy,
        steel,
        ink,
        paper: '#FFFFFF',
        alert: '#A23B2E',
        // The ported visualizers use blue / gray / purple / indigo / pink.
        blue: navy,
        gray: ink,
        purple: steel,
        indigo: navy,
        pink: steel,
      },
      fontFamily: {
        sans: ['var(--font-sans)', 'system-ui', 'sans-serif'],
        display: ['var(--font-sans)', 'system-ui', 'sans-serif'],
        mono: ['ui-monospace', 'SFMono-Regular', 'Menlo', 'Consolas', 'monospace'],
      },
      maxWidth: {
        page: '90rem',
        measure: '38rem',
      },
      transitionTimingFunction: {
        house: 'cubic-bezier(0.76, 0, 0.24, 1)',
      },
      typography: ({ theme }) => ({
        house: {
          css: {
            '--tw-prose-body': theme('colors.ink.800'),
            '--tw-prose-headings': theme('colors.ink.900'),
            '--tw-prose-links': theme('colors.navy.600'),
            '--tw-prose-bold': theme('colors.ink.900'),
            '--tw-prose-bullets': theme('colors.navy.400'),
            '--tw-prose-counters': theme('colors.navy.500'),
            '--tw-prose-quotes': theme('colors.ink.900'),
            '--tw-prose-quote-borders': theme('colors.navy.600'),
            '--tw-prose-code': theme('colors.navy.800'),
            '--tw-prose-hr': theme('colors.ink.200'),
            '--tw-prose-th-borders': theme('colors.ink.300'),
            '--tw-prose-td-borders': theme('colors.ink.200'),
          },
        },
      }),
    },
  },
  plugins: [require('@tailwindcss/typography')],
};
