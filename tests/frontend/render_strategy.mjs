// Runs the dashboard strategy and the cards' HTML builders outside a browser.
// Usage: node render_strategy.mjs <strategy.js> <input.json>
//   input: { hass, config, details, search, filters }; prints the results as JSON.
import { readFileSync } from "node:fs";
import vm from "node:vm";

const [, , strategyPath, inputPath] = process.argv;
const input = JSON.parse(readFileSync(inputPath, "utf8"));
const elements = {};
const context = {
  HTMLElement: class {},
  customElements: {
    get: (name) => elements[name],
    define: (name, cls) => {
      elements[name] = cls;
    },
  },
  console,
};
context.window = context;
vm.createContext(context);
vm.runInContext(readFileSync(strategyPath, "utf8"), context, { filename: strategyPath });

const { hass, details, search } = input;
const R = elements["playstation-plus-games"].render;
const T = R.texts(hass);
const Strategy = elements["ll-strategy-dashboard-playstation-plus"];
const dashboard = await Strategy.generate(input.config || {}, hass);

const lists = [];
for (const view of dashboard.views) {
  for (const section of view.sections) {
    for (const card of section.cards) {
      if (card.type !== "custom:playstation-plus-games") continue;
      const all = hass.states[card.entity].attributes.games;
      const games = card.catalog ? all.filter((g) => g.catalog === card.catalog) : all;
      lists.push({
        kind: card.kind,
        catalog: card.catalog,
        titles: games.map((g) => g.title),
        html: R.listHtml(games, card.kind, T, hass, { catalog: card.catalog }),
        dialogs: games.map((game) =>
          R.dialogHtml(game, details, "done", {
            kind: card.kind, T, hass, watch: { watched: true, listening: false, error: "a <b>" },
          })),
      });
    }
  }
}

const result = {
  dashboard,
  lists,
  texts: R.all,
  support: R.supportHtml(T),
  groups: R.searchGroups,
  sorts: R.searchSorts,
  watch: {
    off: R.watchHtml(T, {}),
    sent: R.watchHtml(T, { watched: true, listening: true }),
    silent: R.watchHtml(T, { watched: true, listening: false }),
  },
  elements: Object.keys(elements),
};
if (search) {
  const state = { filters: input.filters || {}, open: {}, expanded: {}, narrow: {} };
  result.search = {
    list: R.listHtml(search.games, "search", T, hass),
    facets: R.facetsHtml(search.facets, state, T, hass),
    active: R.activeHtml(R.activeItems(state.filters), T),
  };
}
process.stdout.write(JSON.stringify(result));
