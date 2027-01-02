// Standalone entry: renders the Tirupati film with local fonts only (Root.tsx also registers it for Studio).
import React from "react";
import { Composition, registerRoot } from "remotion";
import { TirupatiBalaji, TOTAL } from "./TirupatiBalaji";
registerRoot(() => <Composition id="TirupatiBalaji" component={TirupatiBalaji} durationInFrames={TOTAL} fps={30} width={1080} height={1920} defaultProps={{ clean: false }} />);
