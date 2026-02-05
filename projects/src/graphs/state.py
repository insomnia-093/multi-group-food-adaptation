from typing import Literal, Optional, List, Dict, Any

from pydantic import BaseModel, Field
from utils.file.file import File


# ==================== 全局状态定义 ====================
class GlobalState(BaseModel):
    """全局状态定义"""
    dish_image: File = Field(..., description="菜品图片")
    user_group: str = Field(..., description="用户群体：老年人、孕妇、健身人群、幼儿家长")
    user_preference: Optional[str] = Field(default="", description="用户个性化需求")
    
    # 图片识别结果
    dish_name: str = Field(default="", description="菜品名称")
    ingredients: List[str] = Field(default=[], description="食材列表")
    nutrition: Dict[str, Any] = Field(default={}, description="营养数据")
    allergens: List[str] = Field(default=[], description="过敏原列表")
    ingredient_text: str = Field(default="", description="配料表文字")
    
    # 群体适配结果
    elderly_content: str = Field(default="", description="老年群体适配内容")
    pregnant_content: str = Field(default="", description="孕妇群体适配内容")
    fitness_content: str = Field(default="", description="健身群体适配内容")
    child_content: str = Field(default="", description="幼儿群体适配内容")
    
    # 最终输出
    final_result: Dict[str, Any] = Field(default={}, description="最终结构化结果")

# ==================== 图输入输出定义 ====================
class GraphInput(BaseModel):
    """工作流的输入"""
    dish_image: File = Field(..., description="菜品图片")
    user_group: Literal["老年人", "孕妇", "健身人群", "幼儿家长"] = Field(..., description="用户群体")
    user_preference: Optional[str] = Field(default="", description="用户个性化需求")

class GraphOutput(BaseModel):
    """工作流的输出"""
    final_result: Dict[str, Any] = Field(..., description="最终分析结果，包含菜品信息和适配建议")

# ==================== 图片识别节点 ====================
class ImageRecognitionInput(BaseModel):
    """图片识别节点的输入"""
    dish_image: File = Field(..., description="菜品图片")

class ImageRecognitionOutput(BaseModel):
    """图片识别节点的输出"""
    dish_name: str = Field(..., description="菜品名称")
    ingredients: List[str] = Field(..., description="食材列表")
    nutrition: Dict[str, Any] = Field(default={}, description="营养数据")
    allergens: List[str] = Field(default=[], description="过敏原列表")
    ingredient_text: str = Field(default="", description="配料表文字")

# ==================== 用户身份分流节点（条件节点输入） ====================
class UserGroupRoutingInput(BaseModel):
    """用户身份分流节点的输入"""
    user_group: str = Field(..., description="用户群体：老年人、孕妇、健身人群、幼儿家长")

# ==================== 老年适配节点 ====================
class ElderlyAdapterInput(BaseModel):
    """老年适配节点的输入"""
    dish_name: str = Field(..., description="菜品名称")
    ingredients: List[str] = Field(..., description="食材列表")
    ingredient_text: str = Field(..., description="配料表文字")
    nutrition: Dict[str, Any] = Field(default={}, description="营养数据")

class ElderlyAdapterOutput(BaseModel):
    """老年适配节点的输出"""
    elderly_content: str = Field(..., description="老年群体适配内容，包含放大的配料表和语音播报文本")

# ==================== 孕妇适配节点 ====================
class PregnantAdapterInput(BaseModel):
    """孕妇适配节点的输入"""
    dish_name: str = Field(..., description="菜品名称")
    ingredients: List[str] = Field(..., description="食材列表")
    allergens: List[str] = Field(default=[], description="过敏原列表")

class PregnantAdapterOutput(BaseModel):
    """孕妇适配节点的输出"""
    pregnant_content: str = Field(..., description="孕妇群体适配内容，包含禁忌食材提示和替代建议")

# ==================== 健身适配节点 ====================
class FitnessAdapterInput(BaseModel):
    """健身适配节点的输入"""
    dish_name: str = Field(..., description="菜品名称")
    ingredients: List[str] = Field(..., description="食材列表")
    nutrition: Dict[str, Any] = Field(default={}, description="营养数据")

class FitnessAdapterOutput(BaseModel):
    """健身适配节点的输出"""
    fitness_content: str = Field(..., description="健身群体适配内容，包含营养数据和健身建议")

# ==================== 幼儿适配节点 ====================
class ChildAdapterInput(BaseModel):
    """幼儿适配节点的输入"""
    dish_name: str = Field(..., description="菜品名称")
    ingredients: List[str] = Field(..., description="食材列表")
    allergens: List[str] = Field(default=[], description="过敏原列表")

class ChildAdapterOutput(BaseModel):
    """幼儿适配节点的输出"""
    child_content: str = Field(..., description="幼儿群体适配内容，包含过敏原提示和儿童友好度评分")

# ==================== 整合输出节点 ====================
class MergeOutputInput(BaseModel):
    """整合输出节点的输入"""
    dish_name: str = Field(..., description="菜品名称")
    ingredients: List[str] = Field(..., description="食材列表")
    nutrition: Dict[str, Any] = Field(default={}, description="营养数据")
    allergens: List[str] = Field(default=[], description="过敏原列表")
    ingredient_text: str = Field(default="", description="配料表文字")
    user_group: str = Field(..., description="用户群体")
    elderly_content: str = Field(default="", description="老年群体适配内容")
    pregnant_content: str = Field(default="", description="孕妇群体适配内容")
    fitness_content: str = Field(default="", description="健身群体适配内容")
    child_content: str = Field(default="", description="幼儿群体适配内容")

class MergeOutputOutput(BaseModel):
    """整合输出节点的输出"""
    final_result: Dict[str, Any] = Field(..., description="最终结构化结果，包含基础信息+专属内容+适配建议")
