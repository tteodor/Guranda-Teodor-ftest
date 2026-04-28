import libcst as cst
from typing import Union

class ArithmeticMutation(cst.CSTTransformer):
    """"Класс для арифметической мутации"""
    def leave_BinaryOperation(self, original_node: cst.BinaryOperation,
                                    updated_node: cst.BinaryOperation) -> Union[cst.BinaryOperation, cst.CSTNode]:
        op = updated_node.operator
        new_op = op
        if isinstance(op, cst.Add):
            new_op = cst.Subtract()
            return updated_node.with_changes(operator = new_op)
        elif isinstance(op, cst.Subtract):
            new_op = cst.Add()
            return updated_node.with_changes(operator = new_op)
        
        return updated_node

class CompareMutation(cst.CSTTransformer):
    """Класс для мутаций сравнений"""
    def leave_Comparison(self, original_node: cst.BinaryOperation,
                                    updated_node: cst.BinaryOperation) -> Union[cst.BinaryOperation, cst.CSTNode]:
        new_signs = []
        for sign in updated_node.comparisons:
            op = sign.operator
            new_op = op
            if isinstance(op, cst.Equal):
                new_op = cst.NotEqual()
            elif isinstance(op, cst.NotEqual):
                new_op = cst.Equal()
            elif isinstance(op, cst.GreaterThan):
                new_op = cst.LowerThan()
            elif isinstance(op, cst.LowerThan()):
                new_op = cst.GreaterThan()        
            
            new_signs.append(sign.with_changes(operator=new_op))
        
        return updated_node.with_changes(comparisons=tuple(new_signs))

