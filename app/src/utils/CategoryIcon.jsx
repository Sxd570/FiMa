import {
  Briefcase,
  Bus,
  Camera,
  Car,
  CircleDollarSign,
  Dumbbell,
  Film,
  Fuel,
  Gamepad2,
  Gift,
  GraduationCap,
  HeartPulse,
  House,
  Laptop,
  Package,
  PawPrint,
  PiggyBank,
  Plane,
  Receipt,
  Repeat,
  Scissors,
  Shield,
  Shirt,
  ShoppingBag,
  ShoppingCart,
  Smartphone,
  Utensils,
  Zap,
} from "lucide-react";

// Budgets and goals are free-text names, so match on keywords. First match
// wins, so specific words come before short ones they contain
// ("healthcare" and "personal care" before "car", "business" before "bus").
const RULES = [
  [["grocer"], ShoppingCart],
  [["fuel", "petrol"], Fuel],
  [["food", "dining", "restaurant", "coffee", "lunch", "dinner"], Utensils],
  [["utilit", "electric", "internet"], Zap],
  [["bill"], Receipt],
  [["health", "medic", "pharma", "doctor"], HeartPulse],
  [["personal care", "salon", "grooming"], Scissors],
  [["gym", "fitness", "sport"], Dumbbell],
  [["salary", "income", "freelance", "business"], Briefcase],
  [["gift", "charity", "donation", "wedding"], Gift],
  [["rent", "house", "home", "renovation", "down payment"], House],
  [["car"], Car],
  [["transport", "metro", "taxi", "bus"], Bus],
  [["trip", "travel", "vacation", "flight"], Plane],
  [["shop", "cloth", "apparel"], ShoppingBag],
  [["shirt", "fashion"], Shirt],
  [["entertain", "movie", "cinema", "concert"], Film],
  [["gaming", "game"], Gamepad2],
  [["subscri", "netflix", "spotify"], Repeat],
  [["educat", "course", "book", "learning", "degree", "tuition"], GraduationCap],
  [["saving", "invest", "retire"], PiggyBank],
  [["pet", "dog"], PawPrint],
  [["emergency", "insurance", "reserve"], Shield],
  [["laptop", "computer"], Laptop],
  [["phone", "mobile"], Smartphone],
  [["camera", "photo"], Camera],
  [["misc", "other"], Package],
];

export function iconFor(name) {
  const n = String(name || "").toLowerCase();
  const match = RULES.find(([words]) => words.some((w) => n.includes(w)));
  return match ? match[1] : CircleDollarSign;
}

export default function CategoryIcon({ name, size = 20 }) {
  const Icon = iconFor(name);
  return <Icon size={size} strokeWidth={1.8} aria-hidden="true" />;
}
