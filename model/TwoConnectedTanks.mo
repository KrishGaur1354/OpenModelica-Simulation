// TwoConnectedTanks.mo
// Two hydraulic tanks connected via a flow resistance.
// Fluid level in the higher tank drops while the lower tank fills,
// eventually reaching equilibrium.
//
// Compile: omc scripts/build_model.mos
// Run:     ./TwoConnectedTanks -override=startTime=0,stopTime=4

model TwoConnectedTanks
  "Two tanks connected by a pipe with flow resistance"

  // tank cross-sectional area (m^2)
  parameter Real A1 = 1.0 "Cross-section area of tank 1";
  parameter Real A2 = 1.0 "Cross-section area of tank 2";

  // flow resistance coefficient between the tanks
  parameter Real R = 1.0 "Flow resistance (s/m^2)";

  // initial water levels (m)
  parameter Real h1_start = 4.0 "Initial level in tank 1";
  parameter Real h2_start = 1.0 "Initial level in tank 2";

  // state variables: water heights
  Real h1(start = h1_start, fixed = true) "Water level in tank 1";
  Real h2(start = h2_start, fixed = true) "Water level in tank 2";

  // flow rate between the tanks
  Real q "Volumetric flow rate from tank 1 to tank 2";

equation
  // flow is proportional to the pressure difference (height difference)
  q = (h1 - h2) / R;

  // conservation of mass for each tank
  A1 * der(h1) = -q;
  A2 * der(h2) = q;

end TwoConnectedTanks;
