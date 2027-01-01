/**
 * Made-up data for the dashboard, until it is connected to the API.
 * Records use the API's field names, so real ones can take their place.
 */

/** The day the fake data ends, which the dashboard treats as today. */
export const FAKE_TODAY = "2026-11-27";
const FIRST_DAY = "2025-01-01";

// [budget, chance per day, lowest amount, highest amount, descriptions]
const SPENDING = [
  ["Food", 0.85, 120, 620, ["Swiggy dinner", "Zomato order", "Office canteen", "Chai and snacks", "Coffee, Third Wave"]],
  ["Groceries", 0.4, 300, 900, ["BigBasket order", "Vegetables", "Blinkit order", "Milk and eggs"]],
  ["Shopping", 0.2, 400, 1900, ["Amazon order", "Myntra order", "Decathlon", "Home supplies"]],
  ["Fuel", 0.2, 400, 1200, ["Petrol, Shell", "Petrol, HP"]],
  ["Utilities", 0.08, 380, 1400, ["Electricity bill", "Phone bill", "Water bill"]],
  ["Entertainment", 0.1, 200, 700, ["Movie tickets", "Bowling", "Concert tickets"]],
];

/** A number from 0 to 1 that is always the same for the same text. */
function random(text) {
  let hash = 2166136261;
  for (const char of text) hash = Math.imul(hash ^ char.charCodeAt(0), 16777619);
  hash = Math.imul(hash ^ (hash >>> 15), 2246822507);
  hash = Math.imul(hash ^ (hash >>> 13), 3266489909);
  return ((hash ^ (hash >>> 16)) >>> 0) / 4294967296;
}

const transaction = (date, type, info, budget, amount) => ({
  transaction_id: `${date} ${info}`,
  transaction_date: date,
  transaction_type: type,
  transaction_info: info,
  budget_name: budget,
  transaction_amount: amount,
});

function transactionsOn(date) {
  const day = date.slice(8);
  const list = [];
  if (day === "01") list.push(transaction(date, "income", "Salary", null, date < "2026" ? 62000 : 68000));
  if (day === "25") list.push(transaction(date, "income", "Freelance payment", null, 18000));

  for (const [budget, chance, low, high, names] of SPENDING) {
    if (random(`${date} ${budget} buys`) > chance) continue;
    const amount = Math.round((low + random(`${date} ${budget} amount`) * (high - low)) / 10) * 10;
    const info = names[Math.floor(random(`${date} ${budget} name`) * names.length)];
    list.push(transaction(date, "expense", info, budget, amount));
  }
  return list;
}

/** Transactions from one day to another, both included, newest first. */
export function getFakeTransactions(from, to) {
  const last = to < FAKE_TODAY ? to : FAKE_TODAY;
  const day = new Date(`${from > FIRST_DAY ? from : FIRST_DAY}T00:00:00Z`);
  const list = [];
  for (let date = day.toISOString().slice(0, 10); date <= last; date = day.toISOString().slice(0, 10)) {
    list.unshift(...transactionsOn(date));
    day.setUTCDate(day.getUTCDate() + 1);
  }
  return list;
}

const goal = (name, saved, target, targetMonth) => ({
  goal_id: name,
  goal_name: name,
  goal_current_amount: saved,
  goal_target_amount: target,
  goal_remaining_amount: target - saved,
  goal_percentage: (saved / target) * 100,
  is_goal_reached: saved >= target,
  goal_target_date: targetMonth,
});

export const fakeGoals = [
  goal("Goa trip", 26000, 40000, "2027-02"),
  goal("Car down payment", 135000, 300000, "2027-05"),
  goal("House fund", 180000, 1000000, "2029-12"),
  goal("Bike insurance", 3000, 18000, "2027-01"),
  goal("Headphones", 8000, 20000, "2026-09"),
];
