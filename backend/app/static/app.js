const state = {
  graph: null,
  vulnerabilities: [],
  propagation: {},
  activeNodeKey: null,
};

document.getElementById("analyzeBtn").addEventListener("click", analyzeProject);

async function analyzeProject() {
  const projectPath = document.getElementById("projectPath").value.trim();
  const method = document.getElementById("method").value;

  const response = await fetch("/api/analyze", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ project_path: projectPath, method }),
  });
  const data = await response.json();

  if (!response.ok) {
    alert(data.error || "分析失败");
    return;
  }

  state.graph = data.graph;
  state.vulnerabilities = data.vulnerabilities;
  state.propagation = data.propagation;
  state.activeNodeKey = data.vulnerabilities[0]?.node_key || null;

  document.getElementById("serviceCount").textContent = data.summary.service_count;
  document.getElementById("dependencyCount").textContent = data.summary.dependency_count;
  document.getElementById("vulnerabilityCount").textContent = data.summary.vulnerability_count;
  document.getElementById("scanId").textContent = `Scan #${data.scan_id}`;

  renderVulnerabilityList();
  renderReport();
  renderGraph();
}

function renderVulnerabilityList() {
  const box = document.getElementById("vulnerabilityList");
  if (!state.vulnerabilities.length) {
    box.innerHTML = "<div class='report-box'>当前未匹配到漏洞数据。</div>";
    return;
  }

  box.innerHTML = state.vulnerabilities
    .map(
      (item) => `
        <div class="vuln-item ${item.node_key === state.activeNodeKey ? "active" : ""}" data-key="${item.node_key}">
          <strong>${item.component_name} ${item.version}</strong>
          <div>${item.cve_id}</div>
          <span class="badge danger-badge">${item.severity}</span>
          <span class="badge">${item.language}</span>
          <div style="margin-top:8px;color:#6b7280;">${item.summary}</div>
        </div>
      `
    )
    .join("");

  box.querySelectorAll(".vuln-item").forEach((node) => {
    node.addEventListener("click", () => {
      state.activeNodeKey = node.dataset.key;
      renderVulnerabilityList();
      renderReport();
      renderGraph();
    });
  });
}

function renderReport() {
  const box = document.getElementById("reportBox");
  const nodeKey = state.activeNodeKey;
  if (!nodeKey) {
    box.textContent = "当前没有可展示的漏洞传播结果。";
    return;
  }

  const vuln = state.vulnerabilities.find((item) => item.node_key === nodeKey);
  const analysis = state.propagation[nodeKey];
  if (!vuln || !analysis) {
    box.textContent = "未找到对应分析结果。";
    return;
  }

  const impacted = analysis.impacted_services || [];
  const pathLines = (analysis.paths || [])
    .map((path) => `<li>${path.join(" -> ")}</li>`)
    .join("");

  box.innerHTML = `
    <div><strong>漏洞组件：</strong>${vuln.component_name} ${vuln.version}</div>
    <div><strong>漏洞编号：</strong>${vuln.cve_id}</div>
    <div><strong>修复建议版本：</strong>${vuln.fixed_version || "暂无"}</div>
    <div><strong>受影响服务数：</strong>${impacted.length}</div>
    <div><strong>受影响服务：</strong>${impacted.map((item) => `${item.name}(${item.language}, 深度 ${item.depth})`).join("；") || "无"}</div>
    <div><strong>传播路径：</strong></div>
    <ol>${pathLines || "<li>无路径</li>"}</ol>
  `;
}

function renderGraph() {
  const svg = d3.select("#graphCanvas");
  svg.selectAll("*").remove();

  if (!state.graph) {
    return;
  }

  const width = document.getElementById("graphCanvas").clientWidth;
  const height = document.getElementById("graphCanvas").clientHeight;
  svg.attr("viewBox", `0 0 ${width} ${height}`);

  const nodes = state.graph.nodes.map(([id, attrs]) => ({ id, ...attrs }));
  const edges = state.graph.edges.map((edge) => ({ ...edge }));
  const highlightedPaths = state.activeNodeKey ? state.propagation[state.activeNodeKey]?.paths || [] : [];
  const highlightedEdgeKeys = new Set();

  highlightedPaths.forEach((path) => {
    for (let i = 0; i < path.length - 1; i += 1) {
      highlightedEdgeKeys.add(`${path[i + 1]}=>${path[i]}`);
    }
  });

  const serviceNodes = nodes.filter((node) => node.component_type === "service");
  const dependencyNodes = nodes.filter((node) => node.component_type === "dependency");
  const columns = [serviceNodes, dependencyNodes];

  columns.forEach((column, index) => {
    const x = index === 0 ? width * 0.26 : width * 0.72;
    const yScale = d3.scalePoint().domain(column.map((item) => item.id)).range([80, height - 80]).padding(0.5);
    column.forEach((node) => {
      node.x = x;
      node.y = yScale(node.id);
    });
  });

  const nodeMap = new Map(nodes.map((node) => [node.id, node]));

  svg
    .append("g")
    .selectAll("line")
    .data(edges)
    .enter()
    .append("line")
    .attr("class", (d) => `edge ${highlightedEdgeKeys.has(`${d.source}=>${d.target}`) ? "highlight" : ""}`)
    .attr("x1", (d) => nodeMap.get(d.source)?.x || 0)
    .attr("y1", (d) => nodeMap.get(d.source)?.y || 0)
    .attr("x2", (d) => nodeMap.get(d.target)?.x || 0)
    .attr("y2", (d) => nodeMap.get(d.target)?.y || 0);

  const group = svg.append("g").selectAll("g").data(nodes).enter().append("g");

  group
    .append("circle")
    .attr("cx", (d) => d.x)
    .attr("cy", (d) => d.y)
    .attr("r", 22)
    .attr("fill", (d) => {
      if (d.key === state.activeNodeKey) {
        return "#b42318";
      }
      if (d.component_type === "service") {
        return "#0f766e";
      }
      return "#d9c39b";
    });

  group
    .append("text")
    .attr("class", "node-label")
    .attr("x", (d) => d.x)
    .attr("y", (d) => d.y + 42)
    .attr("text-anchor", "middle")
    .text((d) => (d.name.length > 20 ? `${d.name.slice(0, 20)}...` : d.name));
}

analyzeProject();
