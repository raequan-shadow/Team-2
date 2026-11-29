import { useState } from 'react';
import { usePolledApi } from './usePolledApi.js';

function mapSpotsResponse(spots) {
  return spots.map(spot => ({
    deckId: spot.deck_id,
    level: String(spot.level),
    section: spot.section,
    id: spot.spot_id,
    occupied: Boolean(spot.occupied),
  }));
}

export function useSpotAvailability() {
  const [refreshKey, setRefreshKey] = useState(0);

  const { data, failed } = usePolledApi(
    '/api/spots',
    mapSpotsResponse,
    undefined,
    refreshKey
  );

  return {
    spots: failed ? null : data,
    refresh: () => setRefreshKey(current => current + 1),
  };
}
