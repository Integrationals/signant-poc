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
Diag_Node = insFld(foldersTree, gFld("Model", "diagram.htm"))
Diag_Node.iconSrc = ICONPATH + "Gif/diagram.gif"
Diag_Node.iconSrcClosed = ICONPATH + "Gif/diagram.gif"
Model_Node = insFld(Diag_Node, gFld("Logical", "Content/Model_0ec475a2296b4845a200a11582bcb9f2.htm"))
Model_Node.iconSrc = ICONPATH + "Gif/logical.gif"
Model_Node.iconSrcClosed = ICONPATH + "Gif/logical.gif"
{
Submodel_33c3cdfe9f3b44f39d24558a28668c92 = insFld(Model_Node, gFld("Main Model", "Content/Submodel_33c3cdfe9f3b44f39d24558a28668c92.htm"))
Submodel_33c3cdfe9f3b44f39d24558a28668c92.iconSrc = ICONPATH + "Gif/logmain.gif"
Submodel_33c3cdfe9f3b44f39d24558a28668c92.iconSrcClosed = ICONPATH + "Gif/logmain.gif"
SubmodelImgNode = insDoc(Submodel_33c3cdfe9f3b44f39d24558a28668c92, gLnk("R", "Model Image", "Content/Submodel_33c3cdfe9f3b44f39d24558a28668c92_img.htm"))
SubmodelImgNode.iconSrc = ICONPATH + "Gif/image.gif"
SubmodelImgNode.altTxt = "Model Image"
EntityFolder = insFld(Submodel_33c3cdfe9f3b44f39d24558a28668c92, gFld("Entities", "Content/Sub_33c3cdfe9f3b44f39d24558a28668c92_EntFrame.htm"))
EntityFolder.iconSrc = ICONPATH + "Gif/entfldr.gif"
EntityFolder.iconSrcClosed = ICONPATH + "Gif/entfldr.gif"
AttrFolder = insFld(Submodel_33c3cdfe9f3b44f39d24558a28668c92, gFld("Attributes", "Content/Sub_33c3cdfe9f3b44f39d24558a28668c92_AttrFrame.htm"))
AttrFolder.iconSrc = ICONPATH + "Gif/attr.gif"
AttrFolder.iconSrcClosed = ICONPATH + "Gif/attr.gif"
IndexFolder = insFld(Submodel_33c3cdfe9f3b44f39d24558a28668c92, gFld("Keys", "Content/Sub_33c3cdfe9f3b44f39d24558a28668c92_IdxFrame.htm"))
IndexFolder.iconSrc = ICONPATH + "Gif/index.gif"
IndexFolder.iconSrcClosed = ICONPATH + "Gif/index.gif"
RelFolder = insFld(Submodel_33c3cdfe9f3b44f39d24558a28668c92, gFld("Relationships", "Content/Sub_33c3cdfe9f3b44f39d24558a28668c92_RelFrame.htm"))
RelFolder.iconSrc = ICONPATH + "Gif/relfldr.gif"
RelFolder.iconSrcClosed = ICONPATH + "Gif/relfldr.gif"
}
Model_Node = insFld(Diag_Node, gFld("Physical", "Content/Model_3ba60b1cbf5d431f91c11546a968c64e.htm"))
Model_Node.iconSrc = ICONPATH + "Gif/dimensionalmodel.gif"
Model_Node.iconSrcClosed = ICONPATH + "Gif/dimensionalmodel.gif"
{
Submodel_017a2d8855ad4ab8b1f1ca3ad8db4b3e = insFld(Model_Node, gFld("Main Model", "Content/Submodel_017a2d8855ad4ab8b1f1ca3ad8db4b3e.htm"))
Submodel_017a2d8855ad4ab8b1f1ca3ad8db4b3e.iconSrc = ICONPATH + "Gif/grnfldr.gif"
Submodel_017a2d8855ad4ab8b1f1ca3ad8db4b3e.iconSrcClosed = ICONPATH + "Gif/grnfldr.gif"
EntityFolder = insFld(Submodel_017a2d8855ad4ab8b1f1ca3ad8db4b3e, gFld("Tables", "Content/Sub_017a2d8855ad4ab8b1f1ca3ad8db4b3e_EntFrame.htm"))
EntityFolder.iconSrc = ICONPATH + "Gif/entfldr.gif"
EntityFolder.iconSrcClosed = ICONPATH + "Gif/entfldr.gif"
AttrFolder = insFld(Submodel_017a2d8855ad4ab8b1f1ca3ad8db4b3e, gFld("Columns", "Content/Sub_017a2d8855ad4ab8b1f1ca3ad8db4b3e_AttrFrame.htm"))
AttrFolder.iconSrc = ICONPATH + "Gif/attr.gif"
AttrFolder.iconSrcClosed = ICONPATH + "Gif/attr.gif"
IndexFolder = insFld(Submodel_017a2d8855ad4ab8b1f1ca3ad8db4b3e, gFld("Indexes", "Content/Sub_017a2d8855ad4ab8b1f1ca3ad8db4b3e_IdxFrame.htm"))
IndexFolder.iconSrc = ICONPATH + "Gif/index.gif"
IndexFolder.iconSrcClosed = ICONPATH + "Gif/index.gif"
RelFolder = insFld(Submodel_017a2d8855ad4ab8b1f1ca3ad8db4b3e, gFld("Foreign Keys", "Content/Sub_017a2d8855ad4ab8b1f1ca3ad8db4b3e_RelFrame.htm"))
RelFolder.iconSrc = ICONPATH + "Gif/relfldr.gif"
RelFolder.iconSrcClosed = ICONPATH + "Gif/relfldr.gif"
}
}
