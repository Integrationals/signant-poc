// You can find instructions for this file here:
// http://www.treeview.net

// Decide if the names are links or just the icons
USETEXTLINKS = 1  //replace 0 with 1 for hyperlinks

// Decide if the tree is to start all open or just showing the root folders
STARTALLOPEN = 0 //replace 0 with 1 to show the whole tree

ICONPATH = 'Support/' //change if the gif's folder is a subfolder, for example: 'images/'


USEICONS = 1

{
foldersTree = gFld("Title", "title.htm")
foldersTree.iconSrc = ICONPATH + "Gif/globe.gif"
Diag_Node = insFld(foldersTree, gFld("Clinical UDM integration layer.DM1", "diagram.htm"))
Diag_Node.iconSrc = ICONPATH + "Gif/diagram.gif"
Diag_Node.iconSrcClosed = ICONPATH + "Gif/diagram.gif"
Model_Node = insFld(Diag_Node, gFld("Logical", "Content/Model_af4f69e2d80b4367a555f12e63f2ec22.htm"))
Model_Node.iconSrc = ICONPATH + "Gif/logical.gif"
Model_Node.iconSrcClosed = ICONPATH + "Gif/logical.gif"
{
Submodel_44691b803ea443708649531d7938d24c = insFld(Model_Node, gFld("Main Model", "Content/Submodel_44691b803ea443708649531d7938d24c.htm"))
Submodel_44691b803ea443708649531d7938d24c.iconSrc = ICONPATH + "Gif/logmain.gif"
Submodel_44691b803ea443708649531d7938d24c.iconSrcClosed = ICONPATH + "Gif/logmain.gif"
SubmodelImgNode = insDoc(Submodel_44691b803ea443708649531d7938d24c, gLnk("R", "Model Image", "Content/Submodel_44691b803ea443708649531d7938d24c_img.htm"))
SubmodelImgNode.iconSrc = ICONPATH + "Gif/image.gif"
SubmodelImgNode.altTxt = "Model Image"
EntityFolder = insFld(Submodel_44691b803ea443708649531d7938d24c, gFld("Entities", "Content/Sub_44691b803ea443708649531d7938d24c_EntFrame.htm"))
EntityFolder.iconSrc = ICONPATH + "Gif/entfldr.gif"
EntityFolder.iconSrcClosed = ICONPATH + "Gif/entfldr.gif"
AttrFolder = insFld(Submodel_44691b803ea443708649531d7938d24c, gFld("Attributes", "Content/Sub_44691b803ea443708649531d7938d24c_AttrFrame.htm"))
AttrFolder.iconSrc = ICONPATH + "Gif/attr.gif"
AttrFolder.iconSrcClosed = ICONPATH + "Gif/attr.gif"
IndexFolder = insFld(Submodel_44691b803ea443708649531d7938d24c, gFld("Keys", "Content/Sub_44691b803ea443708649531d7938d24c_IdxFrame.htm"))
IndexFolder.iconSrc = ICONPATH + "Gif/index.gif"
IndexFolder.iconSrcClosed = ICONPATH + "Gif/index.gif"
RelFolder = insFld(Submodel_44691b803ea443708649531d7938d24c, gFld("Relationships", "Content/Sub_44691b803ea443708649531d7938d24c_RelFrame.htm"))
RelFolder.iconSrc = ICONPATH + "Gif/relfldr.gif"
RelFolder.iconSrcClosed = ICONPATH + "Gif/relfldr.gif"
}
{
Submodel_0b1abe25f87445d08781b684c19009e6 = insFld(Model_Node, gFld("Healthcare", "Content/Submodel_0b1abe25f87445d08781b684c19009e6.htm"))
Submodel_0b1abe25f87445d08781b684c19009e6.iconSrc = ICONPATH + "Gif/submodel.gif"
Submodel_0b1abe25f87445d08781b684c19009e6.iconSrcClosed = ICONPATH + "Gif/submodel.gif"
SubmodelImgNode = insDoc(Submodel_0b1abe25f87445d08781b684c19009e6, gLnk("R", "Model Image", "Content/Submodel_0b1abe25f87445d08781b684c19009e6_img.htm"))
SubmodelImgNode.iconSrc = ICONPATH + "Gif/image.gif"
SubmodelImgNode.altTxt = "Model Image"
EntityFolder = insFld(Submodel_0b1abe25f87445d08781b684c19009e6, gFld("Entities", "Content/Sub_0b1abe25f87445d08781b684c19009e6_EntFrame.htm"))
EntityFolder.iconSrc = ICONPATH + "Gif/entfldr.gif"
EntityFolder.iconSrcClosed = ICONPATH + "Gif/entfldr.gif"
AttrFolder = insFld(Submodel_0b1abe25f87445d08781b684c19009e6, gFld("Attributes", "Content/Sub_0b1abe25f87445d08781b684c19009e6_AttrFrame.htm"))
AttrFolder.iconSrc = ICONPATH + "Gif/attr.gif"
AttrFolder.iconSrcClosed = ICONPATH + "Gif/attr.gif"
IndexFolder = insFld(Submodel_0b1abe25f87445d08781b684c19009e6, gFld("Keys", "Content/Sub_0b1abe25f87445d08781b684c19009e6_IdxFrame.htm"))
IndexFolder.iconSrc = ICONPATH + "Gif/index.gif"
IndexFolder.iconSrcClosed = ICONPATH + "Gif/index.gif"
RelFolder = insFld(Submodel_0b1abe25f87445d08781b684c19009e6, gFld("Relationships", "Content/Sub_0b1abe25f87445d08781b684c19009e6_RelFrame.htm"))
RelFolder.iconSrc = ICONPATH + "Gif/relfldr.gif"
RelFolder.iconSrcClosed = ICONPATH + "Gif/relfldr.gif"
}
{
Submodel_b3adbff05969437a818ad8e03e8e8be4 = insFld(Model_Node, gFld("Party", "Content/Submodel_b3adbff05969437a818ad8e03e8e8be4.htm"))
Submodel_b3adbff05969437a818ad8e03e8e8be4.iconSrc = ICONPATH + "Gif/submodel.gif"
Submodel_b3adbff05969437a818ad8e03e8e8be4.iconSrcClosed = ICONPATH + "Gif/submodel.gif"
SubmodelImgNode = insDoc(Submodel_b3adbff05969437a818ad8e03e8e8be4, gLnk("R", "Model Image", "Content/Submodel_b3adbff05969437a818ad8e03e8e8be4_img.htm"))
SubmodelImgNode.iconSrc = ICONPATH + "Gif/image.gif"
SubmodelImgNode.altTxt = "Model Image"
EntityFolder = insFld(Submodel_b3adbff05969437a818ad8e03e8e8be4, gFld("Entities", "Content/Sub_b3adbff05969437a818ad8e03e8e8be4_EntFrame.htm"))
EntityFolder.iconSrc = ICONPATH + "Gif/entfldr.gif"
EntityFolder.iconSrcClosed = ICONPATH + "Gif/entfldr.gif"
AttrFolder = insFld(Submodel_b3adbff05969437a818ad8e03e8e8be4, gFld("Attributes", "Content/Sub_b3adbff05969437a818ad8e03e8e8be4_AttrFrame.htm"))
AttrFolder.iconSrc = ICONPATH + "Gif/attr.gif"
AttrFolder.iconSrcClosed = ICONPATH + "Gif/attr.gif"
IndexFolder = insFld(Submodel_b3adbff05969437a818ad8e03e8e8be4, gFld("Keys", "Content/Sub_b3adbff05969437a818ad8e03e8e8be4_IdxFrame.htm"))
IndexFolder.iconSrc = ICONPATH + "Gif/index.gif"
IndexFolder.iconSrcClosed = ICONPATH + "Gif/index.gif"
RelFolder = insFld(Submodel_b3adbff05969437a818ad8e03e8e8be4, gFld("Relationships", "Content/Sub_b3adbff05969437a818ad8e03e8e8be4_RelFrame.htm"))
RelFolder.iconSrc = ICONPATH + "Gif/relfldr.gif"
RelFolder.iconSrcClosed = ICONPATH + "Gif/relfldr.gif"
}
{
Submodel_8375b98e9582453f84f6d80de6fedba8 = insFld(Model_Node, gFld("Work Effort", "Content/Submodel_8375b98e9582453f84f6d80de6fedba8.htm"))
Submodel_8375b98e9582453f84f6d80de6fedba8.iconSrc = ICONPATH + "Gif/submodel.gif"
Submodel_8375b98e9582453f84f6d80de6fedba8.iconSrcClosed = ICONPATH + "Gif/submodel.gif"
SubmodelImgNode = insDoc(Submodel_8375b98e9582453f84f6d80de6fedba8, gLnk("R", "Model Image", "Content/Submodel_8375b98e9582453f84f6d80de6fedba8_img.htm"))
SubmodelImgNode.iconSrc = ICONPATH + "Gif/image.gif"
SubmodelImgNode.altTxt = "Model Image"
EntityFolder = insFld(Submodel_8375b98e9582453f84f6d80de6fedba8, gFld("Entities", "Content/Sub_8375b98e9582453f84f6d80de6fedba8_EntFrame.htm"))
EntityFolder.iconSrc = ICONPATH + "Gif/entfldr.gif"
EntityFolder.iconSrcClosed = ICONPATH + "Gif/entfldr.gif"
AttrFolder = insFld(Submodel_8375b98e9582453f84f6d80de6fedba8, gFld("Attributes", "Content/Sub_8375b98e9582453f84f6d80de6fedba8_AttrFrame.htm"))
AttrFolder.iconSrc = ICONPATH + "Gif/attr.gif"
AttrFolder.iconSrcClosed = ICONPATH + "Gif/attr.gif"
IndexFolder = insFld(Submodel_8375b98e9582453f84f6d80de6fedba8, gFld("Keys", "Content/Sub_8375b98e9582453f84f6d80de6fedba8_IdxFrame.htm"))
IndexFolder.iconSrc = ICONPATH + "Gif/index.gif"
IndexFolder.iconSrcClosed = ICONPATH + "Gif/index.gif"
RelFolder = insFld(Submodel_8375b98e9582453f84f6d80de6fedba8, gFld("Relationships", "Content/Sub_8375b98e9582453f84f6d80de6fedba8_RelFrame.htm"))
RelFolder.iconSrc = ICONPATH + "Gif/relfldr.gif"
RelFolder.iconSrcClosed = ICONPATH + "Gif/relfldr.gif"
}
Model_Node = insFld(Diag_Node, gFld("Physical", "Content/Model_f8319d9c9f834654bb71f4ca28b1b16e.htm"))
Model_Node.iconSrc = ICONPATH + "Gif/physical.gif"
Model_Node.iconSrcClosed = ICONPATH + "Gif/physical.gif"
{
Submodel_311f41c664fa492d88ebeeb0f28a3393 = insFld(Model_Node, gFld("Main Model", "Content/Submodel_311f41c664fa492d88ebeeb0f28a3393.htm"))
Submodel_311f41c664fa492d88ebeeb0f28a3393.iconSrc = ICONPATH + "Gif/grnfldr.gif"
Submodel_311f41c664fa492d88ebeeb0f28a3393.iconSrcClosed = ICONPATH + "Gif/grnfldr.gif"
EntityFolder = insFld(Submodel_311f41c664fa492d88ebeeb0f28a3393, gFld("Tables", "Content/Sub_311f41c664fa492d88ebeeb0f28a3393_EntFrame.htm"))
EntityFolder.iconSrc = ICONPATH + "Gif/entfldr.gif"
EntityFolder.iconSrcClosed = ICONPATH + "Gif/entfldr.gif"
AttrFolder = insFld(Submodel_311f41c664fa492d88ebeeb0f28a3393, gFld("Columns", "Content/Sub_311f41c664fa492d88ebeeb0f28a3393_AttrFrame.htm"))
AttrFolder.iconSrc = ICONPATH + "Gif/attr.gif"
AttrFolder.iconSrcClosed = ICONPATH + "Gif/attr.gif"
IndexFolder = insFld(Submodel_311f41c664fa492d88ebeeb0f28a3393, gFld("Indexes", "Content/Sub_311f41c664fa492d88ebeeb0f28a3393_IdxFrame.htm"))
IndexFolder.iconSrc = ICONPATH + "Gif/index.gif"
IndexFolder.iconSrcClosed = ICONPATH + "Gif/index.gif"
RelFolder = insFld(Submodel_311f41c664fa492d88ebeeb0f28a3393, gFld("Foreign Keys", "Content/Sub_311f41c664fa492d88ebeeb0f28a3393_RelFrame.htm"))
RelFolder.iconSrc = ICONPATH + "Gif/relfldr.gif"
RelFolder.iconSrcClosed = ICONPATH + "Gif/relfldr.gif"
}
}
