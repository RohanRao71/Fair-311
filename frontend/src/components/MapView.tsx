import { useEffect, useRef } from "react";
import { GeoJSON, MapContainer } from "react-leaflet";
import type { GeoJSON as LeafletGeoJSON, Layer, PathOptions } from "leaflet";
import type { Frame } from "../api";

// Sequential single-hue ramp (light -> dark) for open backlog per 1,000 renter households.
export const BINS = [0.25, 0.5, 1, 2, 4];
export const RAMP = ["#eaf3fd", "#b7d6f8", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"];
const NO_DATA = "#e7e7e7";
const INSPECTED = "#191919";

function color(v: number | null | undefined): string {
  if (v == null) return NO_DATA;
  let i = 0;
  while (i < BINS.length && v >= BINS[i]) i++;
  return RAMP[i];
}

interface Props {
  geo: GeoJSON.FeatureCollection | null;
  frame: Frame | undefined;
  height?: number;
}

export function MapView({ geo, frame, height = 520 }: Props) {
  const layer = useRef<LeafletGeoJSON | null>(null);
  const latest = useRef<Frame | undefined>(frame);
  latest.current = frame;

  const style = (f?: GeoJSON.Feature): PathOptions => {
    const code = f?.properties?.nta_code as string;
    const s = latest.current?.ntas[code];
    const residential = f?.properties?.income_quartile != null;
    const inspected = !!s && s[3] > 0;
    return {
      fillColor: s ? color(s[4]) : residential ? RAMP[0] : NO_DATA,
      fillOpacity: 0.9,
      color: inspected ? INSPECTED : "#ffffff",
      weight: inspected ? 1.6 : 0.6,
    };
  };

  useEffect(() => {
    layer.current?.setStyle(style);
  }, [frame]); // eslint-disable-line react-hooks/exhaustive-deps

  const onEach = (f: GeoJSON.Feature, l: Layer) => {
    l.bindTooltip(() => {
      const p = f.properties ?? {};
      const s = latest.current?.ntas[p.nta_code];
      const q = p.income_quartile ? `Q${p.income_quartile}` : "non-residential";
      const body = s
        ? `${s[0]} open incidents · oldest ${s[1].toFixed(0)} h<br/>${s[2]} past SLA · ${s[3]} inspections this cycle`
        : "no open backlog";
      return `<b>${p.nta_name}</b> (${p.nta_code}, ${q})<br/>${body}`;
    }, { sticky: true });
  };

  return (
    <div className="map" style={{ height }}>
      {/* No basemap tiles: the NTA polygons are the map, so the dashboard works without internet. */}
      <MapContainer center={[40.705, -73.94]} zoom={10} zoomSnap={0.25} scrollWheelZoom attributionControl={false}
        style={{ height: "100%" }}>
        {geo && <GeoJSON ref={layer} data={geo} style={style} onEachFeature={onEach} />}
      </MapContainer>
      <div className="legend">
        <div className="legend-title">Open incidents per 1,000 renter households</div>
        <div className="legend-row">
          {RAMP.map((c, i) => (
            <span key={c} className="legend-cell">
              <i style={{ background: c }} />
              {i === 0 ? `< ${BINS[0]}` : i === RAMP.length - 1 ? `${BINS[i - 1]}+` : `${BINS[i - 1]}–${BINS[i]}`}
            </span>
          ))}
        </div>
        <div className="legend-row">
          <span className="legend-cell"><i style={{ background: NO_DATA }} />no data</span>
          <span className="legend-cell"><i className="outlined" />inspected this cycle</span>
        </div>
      </div>
    </div>
  );
}
