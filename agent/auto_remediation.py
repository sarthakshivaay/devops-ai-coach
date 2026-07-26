"""
DevOps AI Coach - Auto-Remediation
Automatically fix common system issues
"""
import psutil
import os
import logging
from typing import List, Dict
import subprocess

logger = logging.getLogger(__name__)

class AutoRemediation:
    """Automatically remediate system issues"""
    
    def __init__(self):
        self.enabled = os.getenv('AUTO_REMEDIATION_ENABLED', 'false').lower() == 'true'
        self.dry_run = os.getenv('AUTO_REMEDIATION_DRY_RUN', 'true').lower() == 'true'
        self.cpu_kill_threshold = float(os.getenv('CPU_KILL_THRESHOLD', '90.0'))
        self.memory_kill_threshold = float(os.getenv('MEMORY_KILL_THRESHOLD', '95.0'))
    
    def check_and_remediate(self) -> List[Dict]:
        """Check for issues and remediate if enabled"""
        if not self.enabled:
            logger.debug("Auto-remediation disabled")
            return []
        
        actions = []
        
        # Check CPU hogs
        cpu_actions = self._remediate_cpu_hogs()
        actions.extend(cpu_actions)
        
        # Check memory hogs
        memory_actions = self._remediate_memory_hogs()
        actions.extend(memory_actions)
        
        # Clean temp files
        cleanup_actions = self._cleanup_temp_files()
        actions.extend(cleanup_actions)
        
        return actions
    
    def _remediate_cpu_hogs(self) -> List[Dict]:
        """Kill processes using too much CPU"""
        actions = []
        
        try:
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent']):
                try:
                    cpu = proc.info['cpu_percent']
                    if cpu and cpu > self.cpu_kill_threshold:
                        action = {
                            'type': 'kill_cpu_hog',
                            'pid': proc.info['pid'],
                            'name': proc.info['name'],
                            'cpu_percent': cpu,
                            'status': 'dry_run' if self.dry_run else 'executed',
                        }
                        
                        if not self.dry_run:
                            # Kill process
                            process = psutil.Process(proc.info['pid'])
                            process.terminate()
                            logger.warning(f"Killed CPU hog: {proc.info['name']} (PID: {proc.info['pid']}, CPU: {cpu}%)")
                        else:
                            logger.info(f"[DRY RUN] Would kill: {proc.info['name']} (CPU: {cpu}%)")
                        
                        actions.append(action)
                
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
        
        except Exception as e:
            logger.error(f"Error in CPU remediation: {e}")
        
        return actions
    
    def _remediate_memory_hogs(self) -> List[Dict]:
        """Kill processes using too much memory"""
        actions = []
        
        try:
            memory = psutil.virtual_memory()
            
            if memory.percent > self.memory_kill_threshold:
                # Find top memory consumer
                processes = []
                for proc in psutil.process_iter(['pid', 'name', 'memory_percent']):
                    try:
                        processes.append(proc.info)
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        continue
                
                # Sort by memory usage
                processes.sort(key=lambda x: x.get('memory_percent', 0), reverse=True)
                
                # Kill top consumer
                if processes:
                    top = processes[0]
                    action = {
                        'type': 'kill_memory_hog',
                        'pid': top['pid'],
                        'name': top['name'],
                        'memory_percent': top.get('memory_percent', 0),
                        'status': 'dry_run' if self.dry_run else 'executed',
                    }
                    
                    if not self.dry_run:
                        process = psutil.Process(top['pid'])
                        process.terminate()
                        logger.warning(f"Killed memory hog: {top['name']} (PID: {top['pid']})")
                    else:
                        logger.info(f"[DRY RUN] Would kill: {top['name']}")
                    
                    actions.append(action)
        
        except Exception as e:
            logger.error(f"Error in memory remediation: {e}")
        
        return actions
    
    def _cleanup_temp_files(self) -> List[Dict]:
        """Clean up temporary files"""
        actions = []
        
        try:
            disk = psutil.disk_usage('/')
            
            if disk.percent > 90:
                action = {
                    'type': 'cleanup_temp',
                    'disk_percent': disk.percent,
                    'status': 'dry_run' if self.dry_run else 'executed',
                }
                
                if not self.dry_run:
                    # Clean common temp locations
                    temp_dirs = ['/tmp', os.path.expanduser('~/Downloads')]
                    cleaned = 0
                    
                    for temp_dir in temp_dirs:
                        if os.path.exists(temp_dir):
                            # Clean files older than 7 days
                            subprocess.run(['find', temp_dir, '-type', 'f', '-mtime', '+7', '-delete'], 
                                         capture_output=True)
                            cleaned += 1
                    
                    action['directories_cleaned'] = cleaned
                    logger.info(f"Cleaned {cleaned} temp directories")
                else:
                    logger.info(f"[DRY RUN] Would clean temp files")
                
                actions.append(action)
        
        except Exception as e:
            logger.error(f"Error in cleanup: {e}")
        
        return actions
