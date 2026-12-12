/* Ballpark food lookup for the Recomp app.
   Each row: [aliases (| separated), base unit, kcal per unit, protein g per unit, default amount when none is typed, grams per unit (optional), tag (optional)]
   Base units: oz (cooked weight), ea (one item / one typical serving), cup, tbsp, slice, shot, tsp.
   Values are typical averages, rounded. Good for a ballpark, not a lab. */
const FOODS=[
// ---- beef, pork, game
['ribeye|rib eye|ribeye steak','oz',85,6.8,12],
['steak|sirloin|top sirloin|beef steak','oz',60,8.5,10],
['new york|ny strip|new york strip|strip steak','oz',65,7.5,12],
['filet|filet mignon|tenderloin','oz',65,8,8],
['tri tip|tritip|tri-tip','oz',60,8,8],
['carne asada|flank steak|skirt steak|fajita steak','oz',60,7.5,6],
['brisket','oz',75,7.5,6],
['pulled pork','oz',65,7,6],
['pork chop|pork chops|pork loin','oz',60,8,7],
['pork ribs|ribs|baby back ribs|spare ribs','ea',120,8,6],
['ground beef|hamburger meat|taco meat|beef','oz',77,7,5],
['lean ground beef|90/10 beef|93/7 beef','oz',60,7.5,5],
['burger patty|patty|hamburger patty','ea',230,20,1],
['meatball|meatballs','ea',70,5,4],
['bacon|bacon strip','slice',45,3,3],
['breakfast sausage|sausage link|sausage links','ea',90,4,3],
['sausage|italian sausage|bratwurst|brat|kielbasa|polish sausage','ea',280,12,1],
['sausage patty','ea',190,8,2],
['hot dog|hotdog|frank','ea',180,7,1],
['ham','oz',40,5.5,3],
['pepperoni','oz',140,6,1],
['salami','oz',110,6,1],
['lamb|lamb chop','oz',70,7,6],
['venison|elk','oz',45,8.5,6],
['beef jerky|jerky','oz',80,13,1],
['corned beef','oz',70,5,4],
['roast beef','oz',40,6.5,3],
// ---- poultry
['chicken breast|grilled chicken|chicken|baked chicken','oz',47,8.8,8],
['chicken thigh|chicken thighs|thigh','oz',60,7.5,6],
['rotisserie chicken','oz',55,8,8],
['chicken wing|wings|wing|buffalo wings|hot wings','ea',95,7,8],
['drumstick|chicken leg','ea',140,14,2],
['chicken tender|chicken tenders|chicken strip|chicken strips|tenders','ea',120,8,4],
['chicken nugget|nuggets|nugget','ea',48,2.5,8],
['fried chicken|fried chicken piece','ea',300,20,2],
['ground turkey','oz',55,7.5,5],
['turkey|turkey breast','oz',40,8,5],
['deli turkey|turkey slices|lunch meat|deli meat','oz',30,5,3],
// ---- fish
['salmon','oz',58,6.5,6],
['tuna|canned tuna|tuna can','ea',120,26,1],
['tuna steak|ahi','oz',40,8,6],
['shrimp|prawns','oz',28,6.5,5],
['tilapia|cod|white fish|halibut|fish|mahi','oz',30,6.5,6],
['fish sticks|fish stick','ea',50,2.5,6],
['fish and chips','ea',950,35,1],
['crab','oz',25,5,5],
['lobster','oz',25,5.5,5],
// ---- eggs and dairy
['egg|eggs|fried egg|scrambled eggs|boiled egg|hard boiled egg','ea',72,6.3,2],
['egg white|egg whites','ea',17,3.6,4],
['liquid egg whites|egg beaters','cup',125,26,0.5],
['omelette|omelet','ea',350,22,1],
['milk|whole milk','cup',150,8,1,244],
['2% milk|reduced fat milk','cup',122,8,1,244],
['skim milk|nonfat milk|1% milk','cup',95,8,1,244],
['chocolate milk','cup',200,8,1,244],
['fairlife|fairlife milk','cup',120,13,1,244],
['almond milk','cup',40,1,1,244],
['oat milk','cup',120,3,1,244],
['half and half|half & half','tbsp',20,0.5,2],
['creamer|coffee creamer','tbsp',35,0,2],
['cheese|cheddar|cheddar cheese|shredded cheese|pepper jack|monterey jack','oz',115,7,1],
['cheese slice|american cheese|slice of cheese|sliced cheese','slice',65,4,1],
['mozzarella','oz',85,6,1],
['string cheese','ea',80,7,1],
['parmesan|parm','tbsp',22,2,1],
['cottage cheese','cup',200,25,0.5,226],
['greek yogurt|plain greek yogurt|nonfat greek yogurt','cup',130,23,0.75,227],
['yogurt cup|yogurt|yoplait|chobani','ea',140,10,1],
['butter','tbsp',100,0,1],
['cream cheese','tbsp',50,1,2],
['sour cream','tbsp',25,0.3,2],
['ice cream','cup',270,5,1,140],
['ice cream scoop|scoop of ice cream','ea',140,2.5,2],
// ---- grains and starches
['rice|white rice|steamed rice','cup',205,4,1,158],
['brown rice','cup',215,5,1,195],
['fried rice','cup',240,6,1.5,150],
['spanish rice|mexican rice','cup',220,4,1],
['pasta|noodles|spaghetti noodles|macaroni|penne','cup',220,8,1.5,140],
['spaghetti|spaghetti with sauce|pasta with sauce','cup',260,9,2],
['spaghetti and meatballs','ea',800,35,1],
['bread|toast|slice of bread|white bread|wheat bread','slice',80,3,2],
['sourdough|sourdough bread|texas toast','slice',110,4,2],
['bagel','ea',280,11,1],
['english muffin','ea',130,5,1],
['bun|hamburger bun|hot dog bun|roll|dinner roll','ea',140,4,1],
['croissant','ea',230,5,1],
['muffin|blueberry muffin','ea',400,6,1],
['biscuit','ea',200,4,1],
['biscuits and gravy','ea',700,15,1],
['flour tortilla|tortilla|burrito tortilla','ea',200,5,1],
['small tortilla|taco tortilla','ea',140,4,1],
['corn tortilla|corn tortillas','ea',55,1.4,2],
['potato|baked potato|potatoes','ea',160,4,1],
['sweet potato|yam','ea',110,2,1],
['mashed potatoes','cup',210,4,1],
['fries|french fries|chips side','ea',360,4,1],
['hash brown|hash browns','ea',150,1.5,1],
['tater tots|tots','cup',280,3,1],
['potato salad','cup',360,7,0.5],
['oatmeal|oats|porridge','cup',160,6,1,234],
['cereal','cup',140,3,1.5,30],
['granola','cup',500,12,0.5],
['pancake|pancakes','ea',175,4,3],
['waffle|waffles','ea',220,6,2],
['french toast','slice',180,6,3],
['quinoa','cup',220,8,1],
['beans|black beans|pinto beans|kidney beans|baked beans','cup',230,15,0.5,172],
['refried beans','cup',240,14,0.5],
['rice and beans','cup',220,8,1.5],
['tortilla chips|chips and salsa|chips & salsa','oz',140,2,2],
['chips|potato chips|doritos|lays|bag of chips','oz',155,2,1.5],
['popcorn','cup',35,1,4],
['crackers|cracker','ea',15,0.3,8],
['pretzels','oz',110,3,1],
['goldfish','oz',140,3,1],
// ---- fruit and veg
['banana|bananas','ea',105,1.3,1],
['apple|apples','ea',95,0.5,1],
['orange|oranges|cutie|clementine','ea',60,1.2,1],
['grapes','cup',100,1,1],
['berries|blueberries|raspberries|blackberries|mixed berries','cup',70,1,1],
['strawberries|strawberry','cup',50,1,1],
['watermelon|melon|cantaloupe','cup',50,1,1.5],
['pineapple','cup',80,1,1],
['mango','ea',200,3,1],
['peach|pear|plum|nectarine','ea',60,1,1],
['dried fruit|raisins','oz',85,1,1],
['avocado|avocados','ea',240,3,0.5],
['guacamole|guac','tbsp',25,0.3,4],
['salad|side salad|green salad|lettuce','ea',50,2,1],
['caesar salad','ea',350,8,1],
['chicken salad','ea',500,30,1],
['broccoli','cup',30,2.5,1],
['green beans','cup',40,2,1],
['carrots|carrot','cup',50,1,1],
['corn|corn on the cob','cup',130,5,1],
['peas','cup',120,8,0.5],
['spinach','cup',7,1,2],
['vegetables|veggies|mixed vegetables|mixed veggies|asparagus|zucchini|brussels sprouts|cauliflower|peppers|onions|mushrooms|cucumber|tomato|tomatoes','cup',45,2,1],
// ---- nuts and spreads
['peanut butter|pb','tbsp',95,4,2],
['almond butter','tbsp',100,3.5,2],
['peanuts','oz',160,7,1],
['almonds','oz',165,6,1],
['nuts|cashews|mixed nuts|pistachios|walnuts|pecans|sunflower seeds','oz',170,5,1],
['trail mix','oz',140,4,1.5],
['pb&j|pbj|pb and j|peanut butter and jelly|peanut butter sandwich','ea',380,13,1],
// ---- protein products
['protein shake|whey|whey protein|protein powder|scoop of protein|shake','ea',120,24,1],
['premier protein|premier shake|fairlife shake|fairlife protein|core power|muscle milk|protein drink','ea',160,30,1],
['protein bar|quest bar|barebells|built bar|pure protein bar','ea',210,20,1],
['clif bar|granola bar|nature valley|cereal bar','ea',200,5,1],
['greek yogurt cup|oikos|oikos pro','ea',140,20,1],
// ---- drinks
['beer|beers|lager|pilsner|coors|budweiser|modelo|corona|pacifico','ea',150,1.6,1,null,'alc'],
['light beer|light beers|bud light|coors light|miller lite|michelob ultra|michelob|ultra','ea',100,0.8,1,null,'alc'],
['ipa|ipas|craft beer|stout|pint of beer','ea',220,2,1,null,'alc'],
['hard seltzer|white claw|truly|seltzer','ea',100,0,1,null,'alc'],
['wine|glass of wine|red wine|white wine','ea',125,0,1,null,'alc'],
['whiskey|whisky|vodka|tequila|rum|bourbon|gin|liquor|shot of liquor|fireball|jager','shot',100,0,1,null,'alc'],
['margarita|margaritas','ea',300,0,1,null,'alc'],
['cocktail|mixed drink|old fashioned|mule|moscow mule|rum and coke|whiskey and coke|jack and coke|vodka soda','ea',200,0,1,null,'alc'],
['soda|coke|pepsi|sprite|dr pepper|mountain dew|root beer','ea',150,0,1],
['diet soda|diet coke|coke zero|pepsi zero|zevia|sparkling water|la croix|water|tea|black coffee|coffee|americano|espresso','ea',2,0,1],
['juice|orange juice|apple juice|oj','cup',110,1,1,248],
['latte|cappuccino|flat white','ea',190,12,1],
['mocha|caramel macchiato|vanilla latte','ea',300,12,1],
['frappuccino|frappe|blended coffee','ea',380,5,1],
['energy drink|monster|red bull|rockstar|celsius','ea',110,0,1],
['sugar free energy drink|zero sugar energy|monster zero|red bull sugar free|ghost|bang','ea',10,0,1],
['gatorade|powerade|sports drink','ea',140,0,1],
['gatorade zero|powerade zero|electrolytes|liquid iv|lmnt','ea',10,0,1],
['sweet tea','cup',90,0,2],
['lemonade','cup',100,0,2],
['smoothie','ea',350,8,1],
['kombucha','ea',50,0,1],
// ---- sweets
['cookie|cookies','ea',150,2,2],
['donut|doughnut|donuts','ea',260,3,1],
['candy bar|snickers|reeses|twix|kit kat|m&ms','ea',250,4,1],
['candy|gummies|skittles','oz',110,0,2],
['chocolate|dark chocolate','oz',150,2,1],
['brownie','ea',230,3,1],
['cake|slice of cake|cupcake','ea',350,4,1],
['pie|slice of pie','ea',400,4,1],
['cinnamon roll','ea',420,6,1],
['pastry|danish|scone','ea',350,5,1],
['pop tart|poptart|pop tarts','ea',200,2,2],
['honey','tbsp',64,0,1],
['syrup|maple syrup|pancake syrup','tbsp',52,0,3],
['sugar','tsp',16,0,2],
['jam|jelly','tbsp',50,0,1],
// ---- fast food and restaurant
['big mac','ea',590,25,1],
['quarter pounder|qpc|quarter pounder with cheese','ea',520,30,1],
['mcdouble|double cheeseburger','ea',400,22,1],
['mcchicken','ea',400,14,1],
['egg mcmuffin','ea',310,17,1],
['sausage mcmuffin|sausage egg mcmuffin|mcgriddle','ea',480,20,1],
['whopper','ea',670,31,1],
['double double','ea',670,37,1],
['protein style|double double protein style|protein style burger','ea',520,33,1],
['animal style fries','ea',750,18,1],
['in n out fries|in-n-out fries','ea',370,6,1],
['chick fil a sandwich|chick-fil-a sandwich|chickfila sandwich','ea',440,28,1],
['spicy deluxe|spicy chicken sandwich','ea',550,30,1],
['chicken sandwich|fried chicken sandwich|crispy chicken sandwich','ea',500,28,1],
['grilled chicken sandwich','ea',400,30,1],
['waffle fries','ea',420,5,1],
['chipotle burrito|chipotle','ea',1100,55,1],
['burrito bowl|chipotle bowl','ea',750,50,1],
['burrito|carne asada burrito|chicken burrito','ea',950,45,1],
['california burrito','ea',1150,45,1],
['breakfast burrito','ea',700,30,1],
['taco|tacos|street taco|street tacos|carne asada taco|carne asada tacos|tacos carne asada|asada tacos|al pastor tacos|tacos al pastor|fish taco|fish tacos|chicken tacos|chicken taco|birria tacos|birria','ea',170,9,3],
['crunchwrap','ea',530,16,1],
['quesadilla','ea',600,28,1],
['nachos','ea',900,30,1],
['enchilada|enchiladas','ea',300,14,2],
['tamale|tamales','ea',285,10,2],
['torta','ea',850,40,1],
['pizza|slice of pizza|pizza slice|pepperoni pizza|cheese pizza','slice',290,12,2],
['frozen pizza|personal pizza|personal pan pizza','ea',1100,45,1],
['half a pizza|half pizza|half of a pizza|half a large pizza','ea',1150,50,1],
['whole pizza|entire pizza|large pizza|whole large pizza','ea',2300,100,1],
['steak burrito|chicken bowl|steak bowl|carnitas burrito','ea',950,50,1],
['steak sandwich|cheesesteak|philly cheesesteak|tri tip sandwich','ea',750,40,1],
['horchata','ea',250,2,1],
['hamburger helper','cup',300,15,1.5],
['calzone','ea',1000,45,1],
['subway|6 inch sub|six inch sub|sub','ea',420,25,1],
['footlong|foot long|footlong sub','ea',840,50,1],
['sandwich|deli sandwich|turkey sandwich|ham sandwich','ea',480,25,1],
['club sandwich|blt','ea',550,25,1],
['grilled cheese','ea',400,15,1],
['burger|hamburger|cheeseburger|smash burger','ea',650,32,1],
['bacon cheeseburger','ea',800,40,1],
['hot pocket','ea',300,10,1],
['costco hot dog','ea',570,24,1],
['orange chicken','ea',490,25,1],
['chow mein|lo mein','ea',510,13,1],
['panda express|panda plate|plate from panda','ea',1000,40,1],
['teriyaki chicken|teriyaki|chicken teriyaki|teriyaki plate','ea',800,45,1],
['poke bowl|poke','ea',700,40,1],
['pho','ea',450,30,1],
['ramen','ea',550,20,1],
['instant ramen|cup noodles|top ramen','ea',380,8,1],
['sushi roll|roll of sushi|california roll|spicy tuna roll','ea',300,10,2],
['nigiri|sashimi|piece of sushi','ea',60,4,6],
['fried rice plate|combination plate','ea',900,30,1],
['curry|chicken curry','cup',350,20,1.5],
['mac and cheese|mac & cheese|macaroni and cheese|kraft mac','cup',350,13,1.5],
['lasagna','ea',600,30,1],
['chili','cup',300,20,1.5],
['soup|chicken soup|chicken noodle soup','cup',150,8,1.5],
['clam chowder|chowder|stew|beef stew','cup',260,14,1.5],
['stir fry','cup',250,18,2],
['casserole','cup',350,18,1.5],
['meatloaf','ea',350,22,1],
['pot roast|roast','oz',55,8,6],
['bbq plate|barbecue plate','ea',1100,60,1],
['wrap|chicken wrap','ea',550,30,1],
['salad with chicken|grilled chicken salad|cobb salad','ea',550,40,1],
['spring roll|spring rolls|egg roll|egg rolls','ea',150,4,2],
['cornbread','ea',200,4,1],
['garlic bread','slice',150,4,2],
['grits','cup',180,4,1],
['bagel with cream cheese','ea',380,13,1],
['breakfast sandwich|egg sandwich|bacon egg and cheese|sausage egg and cheese','ea',450,20,1],
['premier protein shake|fairlife protein shake|core power shake|muscle milk shake|protein shake premier','ea',160,30,1],
['taco truck|food truck|drive thru|drive through|restaurant|gas station','ea',0,0,1,null,'skip'],
// ---- sauces and add-ons
['ketchup','tbsp',20,0,2],
['mayo|mayonnaise|aioli','tbsp',95,0,1],
['ranch|ranch dressing|dressing|blue cheese','tbsp',70,0,2],
['bbq sauce|barbecue sauce|teriyaki sauce','tbsp',30,0,2],
['olive oil|oil|cooking oil|avocado oil','tbsp',120,0,1],
['hot sauce|mustard|salsa|soy sauce|pickles|seasoning','tbsp',5,0,1],
['gravy','cup',120,3,0.25],
['hummus','tbsp',35,1,2],
['queso|cheese sauce','tbsp',45,1.5,3]
];

(function(){
const NUM={a:1,an:1,one:1,two:2,three:3,four:4,five:5,six:6,seven:7,eight:8,nine:9,ten:10,eleven:11,twelve:12,half:0.5,couple:2,'a couple':2,few:3,'a few':3,several:3,dozen:12,'a dozen':12};
const UNIT={oz:'oz',ounce:'oz',ounces:'oz',lb:'lb',lbs:'lb',pound:'lb',pounds:'lb',g:'g',gram:'g',grams:'g',kg:'kg',
  cup:'cup',cups:'cup',c:'cup',tbsp:'tbsp',tbs:'tbsp',tablespoon:'tbsp',tablespoons:'tbsp',tsp:'tsp',teaspoon:'tsp',teaspoons:'tsp',
  ml:'ml',l:'l',liter:'l',liters:'l',litre:'l',pint:'pint',pints:'pint',glass:'glass',glasses:'glass',bowl:'bowl',bowls:'bowl',plate:'plate',plates:'plate',
  slice:'slice',slices:'slice',piece:'piece',pieces:'piece',pc:'piece',pcs:'piece',scoop:'scoop',scoops:'scoop',can:'can',cans:'can',bottle:'bottle',bottles:'bottle',
  serving:'serving',servings:'serving',shot:'shot',shots:'shot',pack:'pack',packs:'pack',packet:'pack',packets:'pack',handful:'handful',handfuls:'handful',strip:'slice',strips:'slice',link:'piece',links:'piece',order:'serving',orders:'serving'};
const SIZE={small:0.7,little:0.7,medium:1,regular:1,large:1.35,big:1.35,huge:1.7,giant:1.7,xl:1.7,'extra large':1.7,massive:1.8};
const norm=s=>' '+s.toLowerCase().replace(/[’']/g,'').replace(/[^a-z0-9.&/% \-]/g,' ').replace(/-/g,' ').replace(/\s+/g,' ').trim()+' ';
// alias index, longest first
const IDX=[];
FOODS.forEach((f,i)=>f[0].split('|').forEach(a=>{const n=norm(a).trim();IDX.push([n,i])}));
IDX.sort((a,b)=>b[0].length-a[0].length);
const PROTECT=IDX.filter(([a])=>/ and | & /.test(a)).map(([a])=>a);
function findFood(t){
  for(const [a,i] of IDX){
    const re=new RegExp('(^|\\s)'+a.replace(/[.*+?^${}()|[\]\\]/g,'\\$&').replace(/ /g,'[ _]')+'(e?s)?(?=\\s|$)');
    const m=t.match(re);if(m)return{i,at:m.index,len:m[0].length,alias:a};
  }
  return null;
}
function qtyOf(t){
  let q=null,u=null,size=1;
  // 2x / x2
  let m=t.match(/(?:^|\s)(\d+(?:\.\d+)?)\s*x(?=\s|$)/)||t.match(/(?:^|\s)x\s*(\d+(?:\.\d+)?)(?=\s|$)/);
  let mult=1;if(m){mult=parseFloat(m[1]);t=t.replace(m[0],' ')}
  m=t.match(/(?:^|\s)(\d+)\s+(\d+)\/(\d+)(?=\s|[a-z])/);
  if(m){q=+m[1]+(+m[2])/(+m[3]);t=t.replace(m[0],' ')}
  if(q===null){m=t.match(/(?:^|\s)(\d+)\/(\d+)(?=\s|[a-z])/);if(m){q=(+m[1])/(+m[2]);t=t.replace(m[0],' ')}}
  if(q===null){m=t.match(/(?:^|\s)(\d+(?:\.\d+)?)(?=\s|[a-z])/);if(m){q=parseFloat(m[1]);t=t.replace(m[1],' ')}}
  if(q===null){for(const w of Object.keys(NUM).sort((a,b)=>b.length-a.length)){const r=new RegExp('(^|\\s)'+w+'(\\s|$)');if(r.test(t)){q=NUM[w];t=t.replace(r,' ');break}}}
  if(/(^|\s)half(\s|$)/.test(t)){q=(q||1)*0.5}
  m=t.match(/(?:^|\s)(fl oz|fluid ounces?)(?=\s|$)/);if(m){u='floz';t=t.replace(m[0],' ')}
  if(!u){const words=t.trim().split(/\s+/);for(const w of words){if(UNIT[w]){u=UNIT[w];t=t.replace(new RegExp('(^|\\s)'+w+'(\\s|$)'),' ');break}
    const mm=w.match(/^(\d+(?:\.\d+)?)(oz|lb|lbs|g|kg|ml|cups?|tbsp|tsp)$/);if(mm){q=parseFloat(mm[1]);u=UNIT[mm[2]]||mm[2];t=t.replace(w,' ');break}}}
  for(const s of Object.keys(SIZE).sort((a,b)=>b.length-a.length)){const r=new RegExp('(^|\\s)'+s+'(\\s|$)');if(r.test(t)){size=SIZE[s];break}}
  if(/(^|\s)double(\s|$)/.test(t)&&!/double double|double cheeseburger/.test(t))size*=1.8;
  if(/(^|\s)triple(\s|$)/.test(t))size*=2.5;
  return{q:q===null?null:q*mult,u,size,mult:q===null?mult:1};
}
function baseAmount(f,q,u,size,mult){
  const fu=f[1],def=f[4],fg=f[5];
  const wt={oz:28.35,lb:453.6,g:1,kg:1000}, vol={cup:1,tbsp:1/16,tsp:1/48,ml:1/240,l:1000/240,floz:1/8};
  const cont={glass:1,bowl:1.5,plate:2,pint:2};
  if(u==='oz'&&fu!=='oz'&&!fg)u='floz';
  let b;
  if(u==null){b=q==null?def*mult:(fu==='oz'?q*def:q)}
  else if(wt[u]){const grams=(q??1)*wt[u];b=fu==='oz'?grams/28.35:fg?grams/fg:def}
  else if(vol[u]!=null||cont[u]!=null){
    const n=q??1;
    if(cont[u]!=null&&!['cup','tbsp','tsp'].includes(fu)){b=(u==='pint'&&f[6]==='alc')?n*16/12:(fu==='oz'?n*def:n)}
    else{const cups=n*(vol[u]??cont[u]);
      b=fu==='cup'?cups:fu==='tbsp'?cups*16:fu==='tsp'?cups*48:fu==='oz'?cups*5:fu==='shot'?cups*240/44:cups*240/355}
  }
  else{const n=q??1;
    if(fu==='oz')b=(u==='handful'||u==='slice')?n:n*def;
    else if(u==='handful')b=fu==='cup'?n*0.3:n;
    else if(u==='scoop'&&fu==='cup')b=n*0.5;
    else if(u==='serving'||u==='pack')b=fu==='ea'?n:n*def;
    else b=n}
  return b*size;
}
function prettyAmt(f,b){
  const fu=f[1];const r=x=>Math.round(x*10)/10;
  if(fu==='oz')return `${Math.round(b)} oz`;if(fu==='cup')return `${r(b)} cup${b>1?'s':''}`;if(fu==='tbsp')return `${r(b)} tbsp`;if(fu==='tsp')return `${r(b)} tsp`;
  if(fu==='slice')return `${r(b)} slice${b>1?'s':''}`;if(fu==='shot')return `${r(b)} shot${b>1?'s':''}`;return `× ${r(b)}`;
}
window.estimateFood=function(text){
  let raw=(text||'').toLowerCase().replace(/[’']/g,'');
  PROTECT.forEach(a=>{const re=new RegExp(a.replace(/[.*+?^${}()|[\]\\]/g,'\\$&').replace(/ (and|&) /g,'\\s*(?:and|&)\\s*').replace(/ /g,'\\s+'),'g');raw=raw.replace(re,a.replace(/ /g,'_'))});
  const chunks=raw.split(/,|;|\n|\+|\band\b|&|\bwith\b|\bw\/|\bthen\b|\.(?!\d)/).map(x=>norm(x.replace(/_/g,' ')).trim()).filter(Boolean);
  const items=[],unknown=[];
  chunks.forEach(c0=>{
    // find every food in the chunk, longest names first
    let c=' '+c0+' ';const found=[];
    for(let g=0;g<5;g++){const h=findFood(c);if(!h)break;found.push(h);c=c.slice(0,h.at)+' '+'#'.repeat(h.len-2)+' '+c.slice(h.at+h.len)}
    if(!found.length){const rest=c0.replace(/\b(yesterday|today|i|had|ate|for|breakfast|lunch|dinner|supper|snacks?|omad|meals?|some|of|the|my|about|around|maybe|like|plus|also|just|a|an|and|nothing|till|until|then|skipped|fasted|fasting|none|didnt|eat|no|only|water|am|pm|at|in|morning|night|afternoon|evening|late|early|from|after|before|workout|gym)\b/g,' ').replace(/[\d.]+/g,' ').trim();if(rest.length>2)unknown.push(c0);return}
    found.sort((a,b)=>a.at-b.at);
    found.forEach((h,k)=>{
      const f=FOODS[h.i];
      const prevEnd=k?found[k-1].at+found[k-1].len:0;
      let seg=c.slice(prevEnd,h.at);
      if(k===found.length-1)seg+=' '+c.slice(h.at+h.len);
      seg=seg.replace(/#+/g,' ');
      const qa=qtyOf(' '+seg+' ');
      const b=baseAmount(f,qa.q,qa.u,qa.size,qa.mult);
      const nm=['ipa','blt','pbj','oj','pb'].includes(h.alias)?h.alias.toUpperCase():h.alias.replace(/\b\w/,m=>m.toUpperCase());
      if(f[6]==='skip')return;
      items.push({src:c0,name:nm,amt:prettyAmt(f,b),kcal:Math.round(f[2]*b/5)*5,p:Math.round(f[3]*b),alc:f[6]==='alc'?Math.round(b*10)/10:0});
    });
  });
  const kcal=items.reduce((a,x)=>a+x.kcal,0),p=items.reduce((a,x)=>a+x.p,0),alc=items.reduce((a,x)=>a+x.alc,0);
  return{items,unknown,kcal,p,alc};
};
})();
