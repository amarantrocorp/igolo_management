export type RoomRouteStep =
  | 'home'
  | 'room'
  | 'item-type'
  | 'configure'
  | 'quotation';

export type ParsedRoomPath = {
  slug?: string;
  itemId?: string;
  typeId?: string;
  step: RoomRouteStep;
};

/**
 * Routes:
 *   /                                                  → home
 *   /room/:slug                                        → room dashboard
 *   /room/:slug/items/:itemId                          → choose item type
 *   /room/:slug/items/:itemId/types/:typeId            → configurator (new line)
 *   /quotation                                         → final quotation
 */
export function parseRoomPath(pathname: string): ParsedRoomPath {
  const p = pathname.replace(/\/$/, '') || '/';
  if (p === '/quotation') return { step: 'quotation' };
  if (p === '/' || p === '') return { step: 'home' };

  const configure = p.match(/^\/room\/([^/]+)\/items\/([^/]+)\/types\/([^/]+)$/);
  if (configure) {
    return { slug: configure[1], itemId: configure[2], typeId: configure[3], step: 'configure' };
  }

  const itemType = p.match(/^\/room\/([^/]+)\/items\/([^/]+)$/);
  if (itemType) {
    return { slug: itemType[1], itemId: itemType[2], step: 'item-type' };
  }

  const room = p.match(/^\/room\/([^/]+)$/);
  if (room) return { slug: room[1], step: 'room' };

  return { step: 'home' };
}
