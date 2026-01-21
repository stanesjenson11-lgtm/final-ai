import React from 'react';

/**
 * Flow Editor Component - Visual workflow builder
 * Uses React Flow for DAG visualization
 */

export const FlowEditor: React.FC = () => {
  return (
    <div className=\"flex flex-col h-full bg-gray-50\">
      <div className=\"flex-1 p-4\">
        <div className=\"bg-white rounded-lg shadow p-6\">
          <h2 className=\"text-2xl font-bold mb-4\">Workflow Editor</h2>
          <p className=\"text-gray-600\">
            Drag agents to create workflows. Connect them to define execution flow.
          </p>
          {/* React Flow canvas would be rendered here */}
          <div className=\"mt-6 h-96 bg-gray-100 rounded border-2 border-dashed border-gray-300 flex items-center justify-center\">
            <p className=\"text-gray-500\">Flow editor canvas</p>
          </div>
        </div>
      </div>
    </div>
  );
};
