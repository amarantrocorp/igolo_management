export type RoomSlug =
  | 'foyer'
  | 'living-room'
  | 'dining-area'
  | 'master-bedroom'
  | 'kids-bedroom'
  | 'guest-bedroom'
  | 'parents-bedroom'
  | 'kitchen'
  | 'utility'
  | 'pooja-room'
  | 'bathroom-vanity'
  | 'balcony'
  | 'full-home';

export type RoomDefinition = {
  slug: RoomSlug;
  name: string;
  order: number;
  tagline: string;
};

export const ROOMS: RoomDefinition[] = [
  {
    slug: 'foyer',
    name: 'Foyer',
    order: 0,
    tagline: 'Entry impression, shoe storage, mirror, console and partition planning.',
  },
  {
    slug: 'living-room',
    name: 'Living Room',
    order: 1,
    tagline: 'TV wall, seating wall, crockery, partition and display elements.',
  },
  {
    slug: 'dining-area',
    name: 'Dining Area',
    order: 2,
    tagline: 'Dining wall, crockery, bar unit, storage and decorative panels.',
  },
  {
    slug: 'master-bedroom',
    name: 'Master Bedroom',
    order: 3,
    tagline: 'Wardrobe, bed, dresser, TV, study and wall finishes.',
  },
  {
    slug: 'kids-bedroom',
    name: 'Kids Bedroom',
    order: 4,
    tagline: 'Kids storage, bed, study, toy storage, theme and safety design.',
  },
  {
    slug: 'guest-bedroom',
    name: 'Guest Bedroom',
    order: 5,
    tagline: 'Practical wardrobe, queen bed, side tables and optional TV/work desk.',
  },
  {
    slug: 'parents-bedroom',
    name: 'Parents Bedroom',
    order: 6,
    tagline: 'Comfortable, safe and easy-access furniture for parents.',
  },
  {
    slug: 'kitchen',
    name: 'Kitchen',
    order: 7,
    tagline: 'Modular kitchen units, storage, accessories, countertop and lighting.',
  },
  {
    slug: 'utility',
    name: 'Utility',
    order: 8,
    tagline: 'Laundry, sink, cleaning storage and utility cabinets.',
  },
  {
    slug: 'pooja-room',
    name: 'Pooja Room',
    order: 9,
    tagline: 'Pooja unit, back panel, storage, door, jaali and lighting.',
  },
  {
    slug: 'bathroom-vanity',
    name: 'Bathroom / Vanity',
    order: 10,
    tagline: 'Vanity cabinet, mirror, glass partition and bathroom storage.',
  },
  {
    slug: 'balcony',
    name: 'Balcony',
    order: 11,
    tagline: 'Outdoor storage, seating, planter, flooring and feature wall.',
  },
  {
    slug: 'full-home',
    name: 'Full Home Common Works',
    order: 12,
    tagline: 'Shared works across rooms — ceiling, painting, lighting, flooring and civil work.',
  },
];

export function getRoomBySlug(slug: string): RoomDefinition | undefined {
  return ROOMS.find((r) => r.slug === slug);
}
