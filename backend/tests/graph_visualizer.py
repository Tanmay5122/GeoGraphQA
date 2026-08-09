from __future__ import annotations

import json
from pathlib import Path
import webbrowser


GRAPH_FILE = Path("datasets/graph/India_Test.json")
OUTPUT_FILE = Path("graph_visualization.html")


def load_graph():
    with open(
        GRAPH_FILE,
        "r",
        encoding="utf-8",
    ) as f:
        return json.load(f)


def build_html(graph):

    nodes = graph.get("nodes", [])
    relationships = graph.get("relationships", [])

    # ======================================================
    # BUILD NODE LOOKUPS
    # ======================================================

    node_lookup = {}

    for node in nodes:

        node_id = str(
            node.get("node_id", "")
        )

        node_lookup[node_id] = node

        properties = node.get(
            "properties",
            {},
        )

        # Also map Wikidata ID -> node
        wikidata_id = properties.get(
            "wikidata_id"
        )

        if wikidata_id:

            node_lookup[
                str(wikidata_id)
            ] = node

    # ======================================================
    # CYTOSCAPE NODES
    # ======================================================

    cy_nodes = []

    for index, node in enumerate(nodes):

        node_id = str(
            node.get(
                "node_id",
                f"node_{index}",
            )
        )

        properties = node.get(
            "properties",
            {},
        )

        cy_nodes.append(
            {
                "data": {
                    "id": f"node_{index}",
                    "original_id": node_id,
                    "label": node.get(
                        "name",
                        node_id,
                    ),
                    "type": node.get(
                        "node_type",
                        "ENTITY",
                    ),
                    "description": properties.get(
                        "description",
                        "",
                    ),
                    "wikidata": properties.get(
                        "wikidata_id",
                        "",
                    ),
                }
            }
        )

    # ======================================================
    # MAP EVERY POSSIBLE ID TO CYTOSCAPE NODE ID
    # ======================================================

    cy_id_lookup = {}

    for index, node in enumerate(nodes):

        cy_id = f"node_{index}"

        node_id = str(
            node.get(
                "node_id",
                "",
            )
        )

        cy_id_lookup[node_id] = cy_id

        properties = node.get(
            "properties",
            {},
        )

        wikidata_id = properties.get(
            "wikidata_id"
        )

        if wikidata_id:

            cy_id_lookup[
                str(wikidata_id)
            ] = cy_id

    # ======================================================
    # CYTOSCAPE EDGES
    # ======================================================

    cy_edges = []

    for index, relationship in enumerate(
        relationships
    ):

        source_id = str(
            relationship.get(
                "source_id",
                "",
            )
        )

        target_id = str(
            relationship.get(
                "target_id",
                "",
            )
        )

        source_cy_id = cy_id_lookup.get(
            source_id
        )

        target_cy_id = cy_id_lookup.get(
            target_id
        )

        # --------------------------------------------------
        # Skip only if we genuinely cannot resolve endpoint
        # --------------------------------------------------

        if (
            source_cy_id is None
            or target_cy_id is None
        ):
            continue

        relation_type = relationship.get(
            "relation_type",
            "RELATED_TO",
        )

        cy_edges.append(
            {
                "data": {
                    "id": f"edge_{index}",
                    "source": source_cy_id,
                    "target": target_cy_id,
                    "label": relation_type,
                }
            }
        )

    # ======================================================
    # GRAPH DATA
    # ======================================================

    elements = {
        "nodes": cy_nodes,
        "edges": cy_edges,
    }

    elements_json = json.dumps(
        elements,
        ensure_ascii=False,
    )

    title = graph.get(
        "source_title",
        "GeoGraphQA",
    )

    # ======================================================
    # HTML
    # ======================================================

    return f"""
<!DOCTYPE html>

<html>

<head>

<meta charset="UTF-8">

<title>
GeoGraphQA Knowledge Graph
</title>

<script src="https://unpkg.com/cytoscape@3.30.4/dist/cytoscape.min.js"></script>

<style>

* {{
    box-sizing: border-box;
}}

body {{
    margin: 0;
    font-family: Arial, sans-serif;
    background: #f8fafc;
    overflow: hidden;
}}

#header {{
    height: 64px;
    background: #111827;
    color: white;

    display: flex;
    align-items: center;

    padding: 0 24px;

    position: relative;
    z-index: 20;
}}

#header h2 {{
    margin: 0;
    font-size: 20px;
}}

#header span {{
    margin-left: 15px;
    font-size: 13px;
    opacity: 0.7;
}}

#graph {{
    position: absolute;

    top: 64px;
    left: 0;
    right: 0;
    bottom: 0;

    background: #ffffff;
}}

#info {{
    position: absolute;

    top: 84px;
    right: 20px;

    width: 300px;

    background: white;

    border-radius: 12px;

    padding: 18px;

    box-shadow:
        0 8px 30px rgba(0,0,0,0.15);

    display: none;

    z-index: 30;
}}

#info h3 {{
    margin-top: 0;
    margin-bottom: 12px;
}}

#info p {{
    font-size: 14px;
    line-height: 1.5;
    margin: 8px 0;
}}

#legend {{
    position: absolute;

    bottom: 20px;
    left: 20px;

    background: white;

    padding: 12px 16px;

    border-radius: 10px;

    box-shadow:
        0 4px 20px rgba(0,0,0,0.12);

    z-index: 20;

    font-size: 13px;
}}

.legend-item {{
    display: flex;
    align-items: center;
    margin: 5px 0;
}}

.dot {{
    width: 13px;
    height: 13px;

    border-radius: 50%;

    margin-right: 8px;
}}

.country {{
    background: #16a34a;
}}

.organization {{
    background: #9333ea;
}}

.city {{
    background: #f59e0b;
}}

.language {{
    background: #dc2626;
}}

.entity {{
    background: #2563eb;
}}

</style>

</head>

<body>

<div id="header">

<h2>
GeoGraphQA Knowledge Graph
</h2>

<span>
{title}
</span>

</div>

<div id="graph"></div>

<div id="info">

<h3 id="info-name"></h3>

<p>
<b>Type:</b>
<span id="info-type"></span>
</p>

<p>
<b>Wikidata:</b>
<span id="info-wikidata"></span>
</p>

<p id="info-description"></p>

</div>

<div id="legend">

<div class="legend-item">
<div class="dot country"></div>
Country
</div>

<div class="legend-item">
<div class="dot organization"></div>
Organization
</div>

<div class="legend-item">
<div class="dot city"></div>
City
</div>

<div class="legend-item">
<div class="dot language"></div>
Language
</div>

</div>

<script>

const elements = {elements_json};

const cy = cytoscape({{

    container:
        document.getElementById("graph"),

    elements: [
        ...elements.nodes,
        ...elements.edges
    ],

    layout: {{
        name: "cose",

        animate: true,

        animationDuration: 800,

        padding: 100,

        nodeRepulsion: 7000,

        idealEdgeLength: 140,

        edgeElasticity: 0.35,

        gravity: 0.25
    }},

    style: [

        // ==================================================
        // DEFAULT NODE
        // ==================================================

        {{
            selector: "node",

            style: {{

                "label": "data(label)",

                "text-valign": "center",

                "text-halign": "center",

                "background-color": "#2563eb",

                "color": "#111827",

                "font-size": "14px",

                "font-weight": "500",

                "width": "65px",

                "height": "65px",

                "border-width": 3,

                "border-color": "#1e40af",

                "text-wrap": "wrap",

                "text-max-width": "100px"
            }}
        }},

        // ==================================================
        // COUNTRY
        // ==================================================

        {{
            selector:
                'node[type="COUNTRY"]',

            style: {{

                "background-color": "#16a34a",

                "width": "80px",

                "height": "80px",

                "border-color": "#15803d"
            }}
        }},

        // ==================================================
        // ORGANIZATION
        // ==================================================

        {{
            selector:
                'node[type="ORGANIZATION"]',

            style: {{

                "background-color": "#9333ea",

                "border-color": "#7e22ce"
            }}
        }},

        // ==================================================
        // CITY
        // ==================================================

        {{
            selector:
                'node[type="CITY"]',

            style: {{

                "background-color": "#f59e0b",

                "border-color": "#d97706"
            }}
        }},

        // ==================================================
        // LANGUAGE
        // ==================================================

        {{
            selector:
                'node[type="LANGUAGE"]',

            style: {{

                "background-color": "#dc2626",

                "border-color": "#b91c1c"
            }}
        }},

        // ==================================================
        // ENTITY
        // ==================================================

        {{
            selector:
                'node[type="ENTITY"]',

            style: {{

                "background-color": "#2563eb"
            }}
        }},

        // ==================================================
        // EDGES
        // ==================================================

        {{
            selector: "edge",

            style: {{

                "curve-style": "bezier",

                "width": 2.5,

                "line-color": "#64748b",

                "target-arrow-color":
                    "#475569",

                "target-arrow-shape":
                    "triangle",

                "label": "data(label)",

                "font-size": "11px",

                "font-weight": "600",

                "color": "#1e293b",

                "text-background-color":
                    "#ffffff",

                "text-background-opacity": 1,

                "text-background-padding":
                    "4px",

                "text-rotation":
                    "autorotate"
            }}
        }},

        // ==================================================
        // SELECTED NODE
        // ==================================================

        {{
            selector: "node:selected",

            style: {{

                "border-width": 6,

                "border-color": "#111827"
            }}
        }},

        // ==================================================
        // SELECTED EDGE
        // ==================================================

        {{
            selector: "edge:selected",

            style: {{

                "width": 5,

                "line-color": "#111827",

                "target-arrow-color":
                    "#111827"
            }}
        }}

    ]

}});


// ======================================================
// NODE CLICK
// ======================================================

cy.on(
    "tap",
    "node",
    function(event) {{

        const node =
            event.target.data();

        document.getElementById(
            "info"
        ).style.display = "block";

        document.getElementById(
            "info-name"
        ).innerText =
            node.label;

        document.getElementById(
            "info-type"
        ).innerText =
            node.type;

        document.getElementById(
            "info-wikidata"
        ).innerText =
            node.wikidata || "N/A";

        document.getElementById(
            "info-description"
        ).innerText =
            node.description || "";

    }}
);


// ======================================================
// EDGE CLICK
// ======================================================

cy.on(
    "tap",
    "edge",
    function(event) {{

        const edge =
            event.target.data();

        document.getElementById(
            "info"
        ).style.display = "block";

        document.getElementById(
            "info-name"
        ).innerText =
            edge.label;

        document.getElementById(
            "info-type"
        ).innerText =
            "Relationship";

        document.getElementById(
            "info-wikidata"
        ).innerText =
            "";

        document.getElementById(
            "info-description"
        ).innerText =
            "Relationship between "
            + event.target.source().data().label
            + " and "
            + event.target.target().data().label;

    }}
);


// ======================================================
// EMPTY SPACE CLICK
// ======================================================

cy.on(
    "tap",
    function(event) {{

        if (
            event.target === cy
        ) {{

            document.getElementById(
                "info"
            ).style.display = "none";

        }}

    }}
);

</script>

</body>

</html>
"""


def main():

    if not GRAPH_FILE.exists():

        print(
            f"Graph file not found: "
            f"{GRAPH_FILE}"
        )

        return

    graph = load_graph()

    html = build_html(graph)

    OUTPUT_FILE.write_text(
        html,
        encoding="utf-8",
    )

    print(
        f"Graph visualization created:"
    )

    print(
        OUTPUT_FILE.resolve()
    )

    webbrowser.open(
        OUTPUT_FILE.resolve().as_uri()
    )


if __name__ == "__main__":
    main()