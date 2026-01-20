import { useEffect, useRef, useState } from "react";
import { Group, Panel } from "react-resizable-panels";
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
import SlidePanel from "./SlidePanel/SlidePanel";
import Separator from '@/components/resizePanel/Separator/Separator';

// --- Типы данных из lineage ---
export type ColumnInfo = {
  column_id: UUID;
  column_name: string;
  // Дополнительные поля при необходимости: type, nullable и т.д.
};

export type GeneralInfo = {
  id: UUID;
  name: string;
  owner: string;
  type: string; // например: 'table', 'view' и т.д.
  raw_text: string;
  columns: Record<string, ColumnInfo>;
  unions: UUID[];
};

export type LinkInfo = {
  column_id: string;
  expression: string | null;
  source_columns_info: Array<{
    object_id: string;
    column_id: string;
  }>;
};

export type LineageNodeData = {
  general_info: GeneralInfo;
  links: LinkInfo[];
};

export type LineageData = Record<string, LineageNodeData>;

// --- Узлы React Flow ---
export type CustomNodeData = {
  label: string;
  type: string;
  rawText: string;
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

type HandlePair = [
  "sourceHandle" | "targetHandle",
  "sourceHandle" | "targetHandle",
  string
];

function makeEdgesLineage(edges: Edge[], handlePairs: HandlePair[], clickedEdgeId: string | null = null): string[] {

  const lineageEdgeIds = new Set<string>();
  if (clickedEdgeId) {
    lineageEdgeIds.add(clickedEdgeId);
  }

  for (const [key1, key2, initialQueue] of handlePairs) {

    const visitedColumnIds = new Set<string>();
    const queue: string[] = [initialQueue];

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
  return Array.from(lineageEdgeIds)
}

function customizeEdges(edges: Edge[], selectedEdgeIds: string[]): Edge[] {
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

function makeUnionEdges(blockInfo: { id: UUID; columns: ColumnInfo[] }, unionInfo: { id: UUID; columns: ColumnInfo[] }): Edge[] {

  const edges: Edge[] = [];

  Object.values(blockInfo.columns).map(blockColumn => {
    const unionColumn = unionInfo.columns.filter(column => column.column_name === blockColumn.column_name)[0];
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

function makeGeneralEdges(blockId: UUID, blockLinks: LinkInfo[], nodes: CustomNode[]): { edges: Edge[], nodes: CustomNode[] } {

  const edges: Edge[] = [];

  for (const link of blockLinks) {

    // Обработка выражений
    for (const column of nodes.filter(e => e.id === blockId)[0].data.schema) {
      if (column.id === link.column_id) {
        column.expression = link.expression;
      }
    };

    if (link.source_columns_info) {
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
function layoutNodes(nodes: CustomNode[], edges: Edge[]): Node[] {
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

function getNodesFromEdge(edge: Edge, nodes: CustomNode[]) {
  const nodesFromEdge: CustomNode[] = [];
  const node = nodes.filter(node => node.id === edge.source || node.id === edge.target)[0];
  if (node) {
    nodesFromEdge.push(node);
  }
  return nodesFromEdge;
}

export default function Diagram({ lineage }: DiagramProps) {
  const [nodes, setNodes, onNodesChange] = useNodesState<CustomNode>([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState<Edge>([]);
  const edgesRef = useRef<Edge[]>([]);
  const [selectedEdgeIds, setSelectedEdgeIds] = useState<string[]>([]);
  const [selectedEdge, setSelectedEdge] = useState<Edge | null>(null);
  const [selectedNodes, setSelectedNodes] = useState<CustomNode[] | null>(null);
  const [isOpenSlidePanel, setOpenSlidePanel] = useState<boolean>(false);

  const onNodeClick = (event: React.MouseEvent, node: CustomNode) => {
    const selectedNode = {
      ...node,
      targetEdges: {},
      sourceEdges: {},
    };
    for (const edge of edges) {
      let columnEdges = null
      let columnHandle = null;
      let linkedNode = null;
      if (edge.source === selectedNode.id) {
        columnEdges = selectedNode.sourceEdges;
        columnHandle = edge.sourceHandle;
        linkedNode = nodes.filter(linkedNode => linkedNode.id === edge.target)[0];
      }
      else if (edge.target === selectedNode.id) {
        columnEdges = selectedNode.targetEdges;
        columnHandle = edge.targetHandle;
        linkedNode = nodes.filter(linkedNode => linkedNode.id === edge.source)[0];
      }
      if (columnEdges && columnHandle) {
        if (columnHandle in columnEdges) {
          columnEdges[columnHandle].push({edge, node: linkedNode});
        }
        else {
          columnEdges[columnHandle] = [{edge, node: linkedNode}];
        }
      }

    }
    setSelectedNodes([selectedNode]);
    setSelectedEdge(null);
  };

  const onEdgeClick = (event: React.MouseEvent, clickedEdge: Edge) => {
    event.stopPropagation();
    const lineageEdgeIds = makeEdgesLineage(
      edges,
      [
        ["targetHandle", "sourceHandle", clickedEdge.targetHandle],
        ["sourceHandle", "targetHandle", clickedEdge.sourceHandle]
      ],
      clickedEdge.id,
    );
    setSelectedEdge(clickedEdge);
    setSelectedEdgeIds(lineageEdgeIds);
    setSelectedNodes(getNodesFromEdge(clickedEdge, nodes));
  };

  const onPaneClick = () => {
    setSelectedNodes(null);
    setSelectedEdge(null);
    setSelectedEdgeIds([]);
  };

  const handleColumnClick = (column: { id: string; title: string; expression: string | null }) => {
    const lineageEdgeIds = makeEdgesLineage(edgesRef.current, [
      ["targetHandle", "sourceHandle", column.id],
      ["sourceHandle", "targetHandle", column.id]
    ]);
    setSelectedEdgeIds(lineageEdgeIds);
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
          rawText: info.general_info.raw_text,
          onColumnClick: handleColumnClick,
        },
      });
    }
    return nodes;
  };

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
    setSelectedEdgeIds([]);
    edgesRef.current = edges;

  }, [lineage]);

  useEffect(() => {
    if (selectedEdgeIds) {
      const customizedEdges = customizeEdges(edges, selectedEdgeIds);
      setEdges(customizedEdges);
    }
  }, [selectedEdgeIds]);

  useEffect(() => {
    if (selectedEdge || selectedNodes) {
      setOpenSlidePanel(true);
    } else {
      setOpenSlidePanel(false);
    };
  }, [selectedEdge, selectedNodes]);

  return (
    <Group>
      <Panel id="left">
        <ReactFlow
          nodes={nodes}
          onNodeClick={onNodeClick}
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
      </Panel>
      {
        isOpenSlidePanel &&
        <>
          <Separator />
          <Panel id="right">
            <SlidePanel
              isOpen={isOpenSlidePanel}
              setOpen={setOpenSlidePanel}
              selectedEdge={selectedEdge}
              selectedNodes={selectedNodes}
            />
          </Panel>
        </>
      }

    </Group >
  );
}
