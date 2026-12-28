const films=[
 {slug:'Tangent',name:'Tangent',car:'Bugatti Type 35B   /   No. 8',frozen:351,arc:14,
  synopsis:'The Bugatti takes a hairpin. Its engine follows the last metre of straight road out into thin air.',
  notes:'Start at the front axle. Watch the brake drum turn with the aluminium spokes. When the bonnet straps let go, follow the crank through its last revolution. In the overhead shot, trace the line of oil between the two tyre marks.',
  cuts:[[0,'Contact'],[72,'Pass'],[156,'First release'],[228,'Straight eight'],[320,'Separation'],[468,'The turn']],
  prints:[[91,'At speed'],[308,'Straight eight'],[351,'Separation'],[544,'Over the valley']]},
 {slug:'The-Braking-Distance',name:'The Braking Distance',car:'Mercedes-Benz 300 SLR   /   No. 17',frozen:410,arc:14,
  synopsis:'The air brake rises. The silver car slows while the machinery under the bonnet overtakes it. Listen for the last piece to stop.',
  notes:'Watch the air brake behind the cockpit. When it catches the air, the nose dips. The camera slips between the frame tubes and follows the third piston until its pin floats free. Look for the race number again on the last piece of bronze.',
  cuts:[[0,'At speed'],[60,'Silver'],[132,'Air brake'],[180,'Inertia'],[252,'Piston No. 3'],[340,'Braking distance'],[480,'The washer']],
  prints:[[84,'On the test strip'],[322,'Piston No. 3'],[454,'Braking distance'],[534,'Thrust washer']]}
];

// Points in the still photograph, measured as percentages from its top left.
// The final number magnifies the fitted image without upsampling the print.
const studies={
 'Tangent':{
  91:[['Cockpit',37,35,3.2],['Bonnet straps',55,42,4.5],['Front axle',74,62,3.6]],
  308:[['Piston rings',35,19,5],['Connecting rods',52,49,3.3],['Crankshaft',65,82,3.8]],
  351:[['Bonnet',31,35,3.3],['Valve springs',56,38,5.4],['The last turn',45.5,49,4.4]],
  544:[['Tyres and oil',44,23,3.1],['Empty engine bay',69,38,6],['Over the edge',35,67,3.8]]},
 'The-Braking-Distance':{
  84:[['Side exhausts',43.4,60,5.2],['Wire spokes',66.2,66,4.3],['Headlamps',84,50,4.2]],
  322:[['Spark plug',31.2,74,4.9],['Piston and pin',52,55,3.1],['Timing gear',84.7,37,3]],
  454:[['Air brake',16.7,49,4.8],['Exhaust headers',53.8,63,5],['Loose headlamp',92.5,65,5.5]],
  534:[['Number 17',38.3,62,6.6],['Oil grooves',54,37,5],['Contact point',40.1,75.5,5.6]]}
};
