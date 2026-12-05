import React from "react";
import { Still } from "remotion";
import { Test } from "./Test";

export const InkRoot: React.FC = () => (
  <>
    <Still id="InkTest" component={Test} width={1200} height={400} />
  </>
);
