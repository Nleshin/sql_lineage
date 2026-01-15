import { useEffect, useState } from "react";
import {
  Background,
  Edge,
  ReactFlow,
  Controls,
  MiniMap,
  Node,
  useNodesState,
  useEdgesState,
  MarkerType
} from "@xyflow/react";
import dagre from "dagre";
import { UUID } from "node:crypto";
import DatabaseSchemaDemo from "./ReactFlowNode/DatabaseSchemaDemo";

// --- Типы данных из lineage ---
export type ColumnInfo = {
  column_id: UUID;
  column_name: string;
  // Дополнительные поля при необходимости: type, nullable и т.д.
};

export type GeneralInfo = {
  id: UUID;
  name: string;
  owner?: string;
  type: string; // например: 'table', 'view' и т.д.
  columns: Record<string, ColumnInfo>;
};

export type LineageNodeData = {
  general_info: GeneralInfo;
  links: {}
  // Другие поля при необходимости: dependencies, metadata и т.д.
};

export type LineageData = Record<string, LineageNodeData>;

// --- Узлы React Flow ---
export type CustomNodeData = {
  label: string;
  type: string;
  width: number;
  height: number;
  schema: {
    id: string;
    title: string;
    type: string | null;
    expression: string | null;
  }[];
  onColumnClick?: (column: { id: string; title: string; expression: string | null }) => void;
};

export type CustomNode = Node<CustomNodeData>;

// --- Пропсы компонента ---
type DiagramProps = {
  lineage: LineageData;
};

const nodeTypes = {
  databaseSchema: DatabaseSchemaDemo,
};

function makeEdgesLineage(edges) {
  
  const lineageEdgeIds = new Set<string>();
  lineageEdgeIds.add(clickedEdge.id);

  for (const [key1, key2] of [["targetHandle", "sourceHandle"], ["sourceHandle", "targetHandle"]]) {

    const visitedColumnIds = new Set<string>();
    const queue: string[] = [clickedEdge[key1]];

    while (queue.length > 0) {
      const columnId = queue.shift();
      if (!columnId || visitedColumnIds.has(columnId)) continue;
      visitedColumnIds.add(columnId);
      for (const edge of edges.filter(edge => !lineageEdgeIds.has(edge.id))) {
        if (edge[key2] === columnId) {
          lineageEdgeIds.add(edge.id);

          // Добавляем противоположный конец ребра в очередь
          const nextColumnId = edge[key1];

          if (nextColumnId && !visitedColumnIds.has(nextColumnId)) {
            queue.push(nextColumnId);
          }
        }
      }
    }
  }
}

function handleColumnClick(column: { id: string; title: string, expression: string | null }) {
  debugger
};

function makeNodes(lineage: LineageData): CustomNode[] {
  const nodes: CustomNode[] = [];

  for (const [id, info] of Object.entries(lineage)) {

    let nodeWidth = 0;
    let nodeHeight = 0;

    // Формируем массив колонок для узла
    const columns = [];
    for (const column of Object.values(info.general_info.columns)) {
      columns.push({
        id: column.column_id,
        title: column.column_name,
        type: null,
        expression: null
      })
      nodeWidth = Math.max(nodeWidth, column.column_name.length);
      nodeHeight += 10;
    }

    // Формируем label для узла
    const nodeOwner = info.general_info.owner ? info.general_info.owner + "." : "";
    const nodeName = info.general_info.name || "";
    const nodeType = info.general_info.type;
    let nodeLabel = nodeType;
    if (nodeName) {
      nodeLabel = `${nodeOwner}${nodeName} - ${nodeType}`;
    }

    // Создаем узел
    nodes.push({
      id,
      position: { x: 0, y: 0 },
      type: "databaseSchema",
      data: {
        label: nodeLabel,
        type: nodeType,
        schema: columns,
        width: Math.max(nodeWidth, nodeLabel.length) * 10,
        height: (nodeHeight + 10) * 3,
        onColumnClick: handleColumnClick,
      },
    });
  }
  return nodes;
}

function customizeEdges(edges: Edge[], selectedEdgeIds): Edge[] {
  const customizeEdges = [];
  for (const edge of edges) {
    customizeEdges.push({
      ...edge,
      style: {
        strokeWidth: selectedEdgeIds.includes(edge.id) ? 3 : 1,
        stroke: selectedEdgeIds.includes(edge.id) ? '#7471fb' : '#666'
      },
      markerEnd: { type: MarkerType.ArrowClosed }
    });
  }

  return customizeEdges;
}

function makeUnionEdges(blockInfo, unionInfo): Edge[] {

  const edges: Edge[] = [];

  Object.values(blockInfo.columns).map((blockColumn, index) => {
    const unionColumn = unionInfo.columns[index];
    if (unionColumn) {
      edges.push({
        id: `${unionInfo.id}(${unionColumn.column_id}) - ${blockInfo.id}(${blockColumn.column_id})`,
        source: unionInfo.id,
        target: blockInfo.id,
        sourceHandle: unionColumn.column_id,
        targetHandle: blockColumn.column_id,
      })
    }
  })

  return edges;
}

function makeGeneralEdges(blockId: UUID, blockLinks, nodes: CustomNode[]): { edges: Edge[], nodes: CustomNode[] } {

  const edges: Edge[] = [];

  for (const link of blockLinks) {
    if (link.source_columns_info) {

      // Обработка выражений
      for (const column of nodes.filter(e => e.id === blockId)[0].data.schema) {
        if (column.id === link.column_id) {
          column.expression = link.expression;
        }
      };

      // Обработка связей
      for (const sourceColumn of link.source_columns_info) {
        edges.push({
          id: `${sourceColumn.object_id}(${sourceColumn.column_id}) - ${blockId}(${link.column_id})`,
          source: sourceColumn.object_id,
          target: blockId,
          sourceHandle: sourceColumn.column_id,
          targetHandle: link.column_id,
        });
      };
    }
  }
  return { edges, nodes };
}

function makeEdges(lineage: LineageData, nodes: CustomNode[]): { edges: Edge[], nodes: CustomNode[] } {

  const edges: Edge[] = [];

  for (const [id, info] of Object.entries(lineage)) {

    // Обработка связей если блок состоит из UNION
    if (info.general_info.unions) {
      for (const unionId of info.general_info.unions) {
        edges.push(...makeUnionEdges(info.general_info, lineage[unionId].general_info));
      }
    }
    else {
      const result = makeGeneralEdges(id, info.links, nodes);
      nodes = result.nodes;
      edges.push(...result.edges);
    }
  }
  return { edges, nodes };
}


// Функция для выравнивания графа
function layoutNodes(nodes: Node[], edges: Edge[]): Node[] {
  const g = new dagre.graphlib.Graph();
  g.setGraph({ rankdir: 'LR', nodesep: 100, ranksep: 200, marginx: 20, marginy: 20 });
  g.setDefaultEdgeLabel(() => ({}));

  // Добавляем узлы
  for (const node of nodes) {
    g.setNode(node.id, { width: node.data.width, height: node.data.height });
  }

  // Добавляем рёбра
  for (const edge of edges) {
    g.setEdge(edge.source, edge.target);
  }

  // Выполняем выравнивание
  dagre.layout(g);

  // Применяем новые позиции
  const layoutedNodes = nodes.map((node) => {
    const nodeWithPosition = g.node(node.id);
    return {
      ...node,
      position: { x: nodeWithPosition.x - node.data.width / 2, y: nodeWithPosition.y - node.data.height / 2 },
    };
  });

  return layoutedNodes;
}

export default function Diagram({ lineage }: DiagramProps) {
  const [nodes, setNodes, onNodesChange] = useNodesState<CustomNode>([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState<Edge>([]);

  const [selectedEdgeIds, setSelectedEdgeIds] = useState<string[]>([]);

  const onEdgeClick = (event: React.MouseEvent, clickedEdge: Edge) => {
    event.stopPropagation();



    setSelectedEdgeIds(Array.from(lineageEdgeIds));
  };

  const onPaneClick = () => {
    setSelectedEdgeIds([]);
  }

  useEffect(() => {

    // Формирование узлов и рёбер
    let nodes = makeNodes(lineage);
    const result = makeEdges(lineage, nodes);
    nodes = result.nodes;
    const edges = result.edges;

    // Применяем выравнивание узлов
    const layoutedNodes = layoutNodes(nodes, edges);
    const customizedEdges = customizeEdges(edges, selectedEdgeIds);

    // Устанавливаем состояние узлов и рёбер
    setNodes(layoutedNodes);
    setEdges(customizedEdges);

  }, [lineage]);

  useEffect(() => {
    if (selectedEdgeIds) {
      const customizedEdges = customizeEdges(edges, selectedEdgeIds);
      setEdges(customizedEdges);
    }
  }, [selectedEdgeIds]);

  return (
    <ReactFlow
      nodes={nodes}
      nodeTypes={nodeTypes}
      onNodesChange={onNodesChange}
      edges={edges}
      onEdgesChange={onEdgesChange}
      onEdgeClick={onEdgeClick}
      onPaneClick={onPaneClick}
      fitView
    >
      <Background />
      <Controls />
      <MiniMap />
    </ReactFlow>
  );
}
