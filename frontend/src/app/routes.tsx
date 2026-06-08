import { createBrowserRouter } from "react-router";
import { Layout } from "./components/Layout";
import { Dashboard } from "./pages/Dashboard";
import { Profile } from "./pages/Profile";
import { MealPlanner } from "./pages/MealPlanner";
import { MacroTracker } from "./pages/MacroTracker";
import { Progress } from "./pages/Progress";
import { GroceryList } from "./pages/GroceryList";
import { InBodyUpload } from "./pages/InBodyUpload";
import { StrengthMonitoring } from "./pages/StrengthMonitoring";

export const router = createBrowserRouter([
  {
    path: "/",
    Component: Layout,
    children: [
      { index: true, Component: Dashboard },
      { path: "profile", Component: Profile },
      { path: "meal-planner", Component: MealPlanner },
      { path: "tracker", Component: MacroTracker },
      { path: "progress", Component: Progress },
      { path: "strength", Component: StrengthMonitoring },
      { path: "grocery", Component: GroceryList },
      { path: "inbody", Component: InBodyUpload },
    ],
  },
]);
