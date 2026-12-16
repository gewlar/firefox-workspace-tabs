const HOST = "workspace_tabs";

const askHost = (action, args = {}) =>
  browser.runtime.sendNativeMessage(HOST, { action, ...args });

const setTitlePrefixes = (prefixes) =>
  Promise.allSettled(
    [...prefixes].map(([id, titlePreface]) => browser.windows.update(id, { titlePreface }))
  );

async function sendTab(workspace) {
  const [tab] = await browser.tabs.query({ active: true, lastFocusedWindow: true });
  const [windows, siblings] = await Promise.all([
    browser.windows.getAll({ windowTypes: ["normal"] }),
    browser.tabs.query({ windowId: tab.windowId }),
  ]);
  const markers = new Map(
    windows
      .filter((w) => w.incognito === tab.incognito)
      .map((w) => [w.id, `[${crypto.randomUUID()}] `])
  );

  let plan;
  try {
    await setTitlePrefixes(markers);
    plan = await askHost("send", {
      markers: [...markers.values()],
      source: markers.get(tab.windowId),
      workspace,
      only_tab: siblings.length === 1,
    });
  } finally {
    setTitlePrefixes([...markers.keys()].map((id) => [id, ""]));
  }

  if (plan.target) {
    const [windowId] = [...markers].find(([, marker]) => marker === plan.target.marker);
    await browser.tabs.move(tab.id, { windowId, index: -1 });
    await browser.tabs.update(tab.id, { active: true });
    await askHost("focus", { address: plan.target.address });
  } else if (plan.openWindow) {
    await browser.windows.create({ tabId: tab.id });
  }
}

browser.commands.onCommand.addListener((command) => sendTab(Number(command.split("-")[1])));
