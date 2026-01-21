"""
Memory Learner - learns from agent behavior
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class MemoryLearner:
    """
    Learns from agent execution patterns
    Summarizes and extracts insights weekly
    """
    
    def __init__(self, short_term_memory: Any, long_term_memory: Any):
        """
        Initialize learner
        
        Args:
            short_term_memory: Short-term memory instance
            long_term_memory: Long-term memory instance
        """
        self.short_term = short_term_memory
        self.long_term = long_term_memory
    
    async def learn_from_execution(
        self,
        execution_id: str,
        agent_id: str,
        tenant_id: str,
        input_text: str,
        output_text: str,
        success: bool,
        execution_time: float,
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        Record execution for learning
        
        Args:
            execution_id: Unique execution ID
            agent_id: Agent ID
            tenant_id: Tenant ID
            input_text: Input text
            output_text: Output text
            success: Whether execution succeeded
            execution_time: Execution time in seconds
            metadata: Additional metadata
        
        Returns:
            True if successful
        """
        
        try:
            # Store in short-term memory for immediate access
            execution_record = {
                "execution_id": execution_id,
                "agent_id": agent_id,
                "input": input_text,
                "output": output_text,
                "success": success,
                "time": execution_time,
                "timestamp": datetime.utcnow().isoformat(),
                "metadata": metadata or {},
            }
            
            await self.short_term.store(
                key=f"execution:{execution_id}",
                value=execution_record,
                tenant_id=tenant_id,
                ttl_seconds=7*24*3600  # 1 week
            )
            
            # Store in long-term memory for learning
            learning_text = f"""
            Agent: {agent_id}
            Input: {input_text}
            Output: {output_text}
            Success: {success}
            Time: {execution_time}s
            """
            
            await self.long_term.store(
                text=learning_text,
                tenant_id=tenant_id,
                metadata={
                    "type": "execution",
                    "agent_id": agent_id,
                    "success": success,
                }
            )
            
            return True
        
        except Exception as e:
            logger.error(f"Error recording execution: {e}")
            return False
    
    async def summarize_week(
        self,
        tenant_id: str,
        agent_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Summarize executions from the past week
        
        Args:
            tenant_id: Tenant ID
            agent_id: Optional agent ID to filter
        
        Returns:
            Summary stats
        """
        
        try:
            # Get executions from past week
            week_ago = (datetime.utcnow() - timedelta(days=7)).isoformat()
            
            executions = []
            
            # Query recent executions
            # This is a simplified version - real implementation would query the database
            
            if not executions:
                return {
                    "period": "last_7_days",
                    "total_executions": 0,
                    "success_rate": 0,
                    "avg_time": 0,
                }
            
            # Calculate statistics
            total = len(executions)
            successful = sum(1 for e in executions if e.get("success", False))
            success_rate = (successful / total * 100) if total > 0 else 0
            avg_time = sum(e.get("time", 0) for e in executions) / total if total > 0 else 0
            
            summary = {
                "period": "last_7_days",
                "total_executions": total,
                "successful": successful,
                "failed": total - successful,
                "success_rate": success_rate,
                "avg_execution_time": avg_time,
                "insights": await self._generate_insights(executions),
            }
            
            logger.info(f"Generated weekly summary for tenant {tenant_id}: {total} executions")
            
            return summary
        
        except Exception as e:
            logger.error(f"Error summarizing week: {e}")
            return {}
    
    async def _generate_insights(self, executions: List[Dict]) -> List[str]:
        """Generate insights from executions"""
        insights = []
        
        if not executions:
            return insights
        
        # Success rate insight
        success_count = sum(1 for e in executions if e.get("success", False))
        success_rate = (success_count / len(executions) * 100) if executions else 0
        
        if success_rate > 90:
            insights.append("Excellent execution success rate")
        elif success_rate > 70:
            insights.append("Good execution success rate")
        else:
            insights.append("Consider investigating failed executions")
        
        # Performance insight
        avg_time = sum(e.get("time", 0) for e in executions) / len(executions) if executions else 0
        if avg_time > 10:
            insights.append("Average execution time is high - consider optimization")
        
        return insights
