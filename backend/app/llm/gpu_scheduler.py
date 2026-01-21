"""
GPU Scheduler - manages GPU resource allocation
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class GPUDevice:
    """Represents a GPU device"""
    device_id: int
    name: str
    total_memory: int  # MB
    available_memory: int  # MB
    current_utilization: float  # 0-100%
    temperature: float  # Celsius
    is_available: bool = True


class GPUScheduler:
    """
    Manages GPU resource allocation
    Prevents over-subscription and monitors health
    """
    
    def __init__(self):
        self.devices: Dict[int, GPUDevice] = {}
        self.allocations: Dict[str, Dict[str, Any]] = {}  # execution_id -> allocation info
    
    def register_device(
        self,
        device_id: int,
        name: str,
        total_memory: int
    ):
        """Register a GPU device"""
        device = GPUDevice(
            device_id=device_id,
            name=name,
            total_memory=total_memory,
            available_memory=total_memory,
            current_utilization=0.0,
            temperature=25.0,
        )
        self.devices[device_id] = device
        logger.info(f"Registered GPU device {device_id}: {name} ({total_memory}MB)")
    
    async def allocate_gpu(
        self,
        execution_id: str,
        memory_required: int,
        model_name: str
    ) -> Optional[int]:
        """
        Allocate GPU for an execution
        
        Args:
            execution_id: Unique execution ID
            memory_required: Memory required in MB
            model_name: Name of the model to run
        
        Returns:
            Device ID if successful, None otherwise
        """
        
        # Find best device
        best_device = None
        for device in self.devices.values():
            if not device.is_available:
                continue
            
            if device.available_memory >= memory_required:
                if best_device is None or device.available_memory < best_device.available_memory:
                    best_device = device
        
        if not best_device:
            logger.warning(f"No GPU device with {memory_required}MB available")
            return None
        
        # Allocate
        best_device.available_memory -= memory_required
        
        self.allocations[execution_id] = {
            "device_id": best_device.device_id,
            "memory": memory_required,
            "model": model_name,
        }
        
        logger.info(f"Allocated GPU {best_device.device_id} for {execution_id}")
        return best_device.device_id
    
    async def deallocate_gpu(self, execution_id: str):
        """Deallocate GPU after execution"""
        if execution_id not in self.allocations:
            return
        
        allocation = self.allocations[execution_id]
        device_id = allocation["device_id"]
        memory = allocation["memory"]
        
        if device_id in self.devices:
            self.devices[device_id].available_memory += memory
            logger.info(f"Deallocated {memory}MB from GPU {device_id}")
        
        del self.allocations[execution_id]
    
    def get_devices_status(self) -> List[Dict[str, Any]]:
        """Get status of all GPU devices"""
        return [
            {
                "device_id": d.device_id,
                "name": d.name,
                "total_memory": d.total_memory,
                "available_memory": d.available_memory,
                "utilization": d.current_utilization,
                "temperature": d.temperature,
                "available": d.is_available,
            }
            for d in self.devices.values()
        ]
    
    def get_scheduler_stats(self) -> Dict[str, Any]:
        """Get scheduler statistics"""
        total_memory = sum(d.total_memory for d in self.devices.values())
        available_memory = sum(d.available_memory for d in self.devices.values())
        
        return {
            "total_devices": len(self.devices),
            "total_memory": total_memory,
            "available_memory": available_memory,
            "allocated_memory": total_memory - available_memory,
            "active_allocations": len(self.allocations),
            "devices": self.get_devices_status(),
        }
